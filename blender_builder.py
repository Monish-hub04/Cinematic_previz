import bpy
import json
import sys
import os
import math

def hex_to_rgb(hex_code):
    hex_code = hex_code.lstrip('#')
    return tuple(int(hex_code[i:i+2], 16) / 255.0 for i in (0, 2, 4)) + (1.0,)

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def build_scene(data):
    # Entities
    for entity in data.get("entities", []):
        obj_type = entity.get("type", "cube").lower()
        pos = entity.get("position", [0, 0, 0])
        scale = entity.get("scale", [1, 1, 1])
        rot = entity.get("rotation", [0, 0, 0]) # in degrees
        
        # Convert rot to radians
        rot_rad = [math.radians(r) for r in rot]
        
        if obj_type == "cube":
            bpy.ops.mesh.primitive_cube_add(location=pos, rotation=rot_rad, scale=scale)
        elif obj_type == "sphere":
            bpy.ops.mesh.primitive_uv_sphere_add(location=pos, rotation=rot_rad, scale=scale)
        elif obj_type == "cylinder":
            bpy.ops.mesh.primitive_cylinder_add(location=pos, rotation=rot_rad, scale=scale)
        elif obj_type == "plane":
            bpy.ops.mesh.primitive_plane_add(location=pos, rotation=rot_rad, scale=scale)
        elif obj_type == "cone":
            bpy.ops.mesh.primitive_cone_add(location=pos, rotation=rot_rad, scale=scale)
        else:
            bpy.ops.mesh.primitive_cube_add(location=pos, rotation=rot_rad, scale=scale)
            
        obj = bpy.context.active_object
        
        # Material
        mat_name = f"Mat_{obj.name}"
        mat = bpy.data.materials.new(name=mat_name)
        mat.use_nodes = True
        
        # In blender 4.0+ the BSDF node name might be 'Principled BSDF'
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        
        color_hex = entity.get("color", "#FFFFFF")
        rgba = hex_to_rgb(color_hex)
        
        if bsdf:
            bsdf.inputs['Base Color'].default_value = rgba
            
            material_type = entity.get("material", "matte").lower()
            if material_type == "glossy":
                bsdf.inputs['Roughness'].default_value = 0.1
            else:
                bsdf.inputs['Roughness'].default_value = 0.8
                
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)
            
    # Lighting
    light_data = data.get("lighting", {})
    if light_data:
        l_type = light_data.get("type", "sun").upper()
        if l_type not in ['POINT', 'SUN', 'SPOT', 'AREA']:
            l_type = 'SUN'
        
        bpy.ops.object.light_add(type=l_type, location=light_data.get("position", [0, 0, 10]))
        light = bpy.context.active_object
        
        intensity = light_data.get("intensity", 1.0)
        # Scale intensity depending on light type
        if l_type == 'SUN':
            light.data.energy = intensity
        else:
            light.data.energy = intensity * 1000  # points/spots need higher values
            
        l_color = hex_to_rgb(light_data.get("color", "#FFFFFF"))
        light.data.color = l_color[:3]

    # Camera
    cam_data = data.get("camera", {})
    if cam_data:
        pos = cam_data.get("position", [0, -10, 0])
        rot = cam_data.get("rotation", [90, 0, 0])
        rot_rad = [math.radians(r) for r in rot]
        
        bpy.ops.object.camera_add(location=pos, rotation=rot_rad)
        cam = bpy.context.active_object
        bpy.context.scene.camera = cam
        
        fov = cam_data.get("fov", 50.0)
        cam.data.angle = math.radians(fov)
        
        # Animation setup
        movement = cam_data.get("movement", "static").lower()
        bpy.context.scene.frame_start = 1
        bpy.context.scene.frame_end = 48
        
        if movement != "static":
            cam.keyframe_insert(data_path="location", frame=1)
            cam.keyframe_insert(data_path="rotation_euler", frame=1)
            
            if movement == "pan_left":
                cam.location[0] -= 5
            elif movement == "pan_right":
                cam.location[0] += 5
            elif movement == "pan_up":
                cam.location[2] += 5
            elif movement == "pan_down":
                cam.location[2] -= 5
            elif movement == "zoom_in":
                # Move closer in the local Z direction of the camera
                # For simplicity, move along world Y
                cam.location[1] += 5
            elif movement == "zoom_out":
                cam.location[1] -= 5
            elif movement == "orbit":
                # Just rotate the camera around its local axis for now
                cam.rotation_euler[2] += math.radians(45)
                
            cam.keyframe_insert(data_path="location", frame=48)
            cam.keyframe_insert(data_path="rotation_euler", frame=48)

def main():
    print("Blender Builder Script Started")
    argv = sys.argv
    try:
        index = argv.index("--") + 1
        json_path = argv[index]
        print(f"JSON Path: {json_path}")
    except (ValueError, IndexError):
        print("Please provide the JSON path after '--'")
        return

    with open(json_path, 'r') as f:
        data = json.load(f)
    print("JSON loaded successfully")

    print("Clearing scene...")
    clear_scene()
    print("Building scene...")
    build_scene(data)
    print("Scene built successfully")

    # Set up rendering
    output_dir = os.path.dirname(os.path.abspath(json_path))
    blend_path = os.path.join(output_dir, "scene.blend")
    video_path = os.path.join(output_dir, "scene_video.mp4")

    # Save the project file
    print(f"Saving blend file to {blend_path}...")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("Blend file saved")

    # Render Animation
    print(f"Rendering animation to {video_path}...")
    # Set up rendering settings
    scene = bpy.context.scene
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.filepath = video_path
    
    bpy.ops.render.render(animation=True)
    print("Rendering completed!")
    
if __name__ == "__main__":
    main()
