"""SAIL Blender MCP Bridge Addon (localhost:9876).

How to install in Blender:
1. Edit -> Preferences -> Add-ons -> Install... -> select this file (blender_mcp_addon.py)
2. Enable 'SAIL Blender MCP Bridge'
3. Open the 3D Viewport sidebar (press N) -> 'SAIL MCP' tab -> click 'Start MCP Server'
"""

bl_info = {
    "name": "SAIL Blender MCP Bridge",
    "author": "SAIL Local AI Lab",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > SAIL MCP",
    "description": "Lightweight local TCP socket bridge on port 9876 for local AI tool calling.",
    "category": "Interface",
}

import json
import queue
import socket
import threading
import bpy

_SERVER_THREAD = None
_STOP_EVENT = threading.Event()
_CMD_QUEUE = queue.Queue()
_RUNNING = False


def _execute_on_main_thread(req):
    cmd_type = req.get("type")
    params = req.get("params") or {}

    if cmd_type == "get_scene_info":
        scene = bpy.context.scene
        objs = [
            {
                "name": o.name,
                "type": o.type,
                "location": [round(v, 3) for v in o.location],
            }
            for o in scene.objects
        ]
        return {
            "status": "ok",
            "scene": scene.name,
            "object_count": len(objs),
            "objects": objs[:50],
            "active_camera": scene.camera.name if scene.camera else None,
        }

    if cmd_type == "execute_code":
        code = params.get("code", "")
        if not code.strip():
            return {"status": "error", "message": "Empty code"}
        env = {"bpy": bpy}
        exec(code, env)
        return {"status": "ok", "message": "Executed bpy code successfully."}

    return {"status": "error", "message": f"Unknown command type: {cmd_type}"}


def _pump_queue():
    while not _CMD_QUEUE.empty():
        req, res_holder, done_ev = _CMD_QUEUE.get_nowait()
        try:
            res_holder["data"] = _execute_on_main_thread(req)
        except Exception as exc:
            res_holder["data"] = {"status": "error", "message": str(exc)}
        finally:
            done_ev.set()
    return 0.05 if _RUNNING else None


def _handle_client(conn):
    with conn:
        conn.settimeout(5.0)
        try:
            raw = conn.recv(65536)
            if not raw:
                return
            req = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            try:
                conn.sendall(json.dumps({"status": "error", "message": str(exc)}).encode("utf-8"))
            except OSError:
                pass
            return
        res_holder = {}
        done_ev = threading.Event()
        _CMD_QUEUE.put((req, res_holder, done_ev))
        done_ev.wait(timeout=10.0)
        reply = res_holder.get("data", {"status": "error", "message": "Timed out waiting for Blender main thread"})
        try:
            conn.sendall(json.dumps(reply).encode("utf-8"))
        except OSError:
            pass


def _server_loop(host="127.0.0.1", port=9876):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((host, port))
    sock.listen(8)
    sock.settimeout(0.5)
    try:
        while not _STOP_EVENT.is_set():
            try:
                conn, _ = sock.accept()
            except socket.timeout:
                continue
            threading.Thread(target=_handle_client, args=(conn,), daemon=True).start()
    finally:
        sock.close()


class SAIL_OT_StartMCP(bpy.types.Operator):
    bl_idname = "sail.start_mcp"
    bl_label = "Start MCP Server (9876)"

    def execute(self, context):
        global _SERVER_THREAD, _RUNNING
        if _RUNNING:
            return {"FINISHED"}
        _STOP_EVENT.clear()
        _RUNNING = True
        _SERVER_THREAD = threading.Thread(target=_server_loop, daemon=True)
        _SERVER_THREAD.start()
        if not bpy.app.timers.is_registered(_pump_queue):
            bpy.app.timers.register(_pump_queue, first_interval=0.05, persistent=True)
        self.report({"INFO"}, "SAIL MCP listening on 127.0.0.1:9876")
        return {"FINISHED"}


class SAIL_OT_StopMCP(bpy.types.Operator):
    bl_idname = "sail.stop_mcp"
    bl_label = "Stop MCP Server"

    def execute(self, context):
        global _RUNNING
        _STOP_EVENT.set()
        _RUNNING = False
        self.report({"INFO"}, "SAIL MCP stopped")
        return {"FINISHED"}


class SAIL_PT_Panel(bpy.types.Panel):
    bl_label = "SAIL MCP Bridge"
    bl_idname = "SAIL_PT_mcp_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SAIL MCP"

    def draw(self, context):
        layout = self.layout
        layout.label(text="Port: 127.0.0.1:9876")
        if _RUNNING:
            layout.label(text="Status: RUNNING", icon="CHECKMARK")
            layout.operator("sail.stop_mcp")
        else:
            layout.label(text="Status: STOPPED", icon="X")
            layout.operator("sail.start_mcp")


def register():
    bpy.utils.register_class(SAIL_OT_StartMCP)
    bpy.utils.register_class(SAIL_OT_StopMCP)
    bpy.utils.register_class(SAIL_PT_Panel)


def unregister():
    global _RUNNING
    _STOP_EVENT.set()
    _RUNNING = False
    bpy.utils.unregister_class(SAIL_PT_Panel)
    bpy.utils.unregister_class(SAIL_OT_StopMCP)
    bpy.utils.unregister_class(SAIL_OT_StartMCP)


if __name__ == "__main__":
    register()
