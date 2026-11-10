"""
grease_pencil_utils.py - Blender Grease Pencil API Wrapper

High-level wrapper functions for Blender's Grease Pencil API.
Handles object creation, materials, strokes, frames, and common operations.
Compatible with Blender 4.3+ Grease Pencil v3 API.

FIXED ISSUES:
- Material mode: Changed 'OPAQUE' to 'LINE' 
- Layer blend_mode: Changed 'NORMAL' to 'REGULAR'
- Added pixel_size parameter for materials
"""

import bpy
import bmesh
from typing import List, Tuple, Optional, Dict, Any, Union

# Type aliases
Point = Tuple[float, float, float]
PointList = List[Point]
Color = Tuple[float, float, float, float]  # RGBA
MaterialIndex = int

# ============================================================================
# GREASE PENCIL OBJECT MANAGEMENT
# ============================================================================

def create_grease_pencil_object(name: str, location: Point = (0, 0, 0)) -> Tuple[bpy.types.Object, bpy.types.GreasePencilv3]:
    """
    Create a new Grease Pencil object.
    Returns tuple of (object, grease_pencil_data)
    """
    bpy.ops.object.grease_pencil_add(type='EMPTY', location=location)
    gp_obj = bpy.context.object
    gp_obj.name = name
    gp_data = gp_obj.data
    gp_data.name = f"{name}_data"
    
    # Ensure object is active and selected
    bpy.context.view_layer.objects.active = gp_obj
    gp_obj.select_set(True)
    
    return gp_obj, gp_data

def get_grease_pencil_object(name: str) -> Optional[Tuple[bpy.types.Object, bpy.types.GreasePencilv3]]:
    """
    Get existing Grease Pencil object by name.
    Returns None if not found.
    """
    if name in bpy.data.objects:
        obj = bpy.data.objects[name]
        if obj.type == 'GREASEPENCIL':
            return obj, obj.data
    return None

def delete_grease_pencil_object(name: str) -> bool:
    """
    Delete Grease Pencil object by name.
    Returns True if deleted, False if not found.
    """
    if name in bpy.data.objects:
        obj = bpy.data.objects[name]
        if obj.type == 'GREASEPENCIL':
            bpy.data.objects.remove(obj, do_unlink=True)
            return True
    return False

def clear_grease_pencil_data(gp_data: bpy.types.GreasePencilv3) -> None:
    """Clear all layers and frames from grease pencil data."""
    gp_data.layers.clear()

# ============================================================================
# MATERIAL MANAGEMENT
# ============================================================================

def create_grease_pencil_material(
    name: str,
    stroke_color: Color = (0.0, 0.0, 0.0, 1.0),
    fill_color: Color = (1.0, 1.0, 1.0, 1.0),
    stroke_width: float = 2.0,
    show_stroke: bool = True,
    show_fill: bool = True,
    pixel_size: float = 100.0
) -> bpy.types.Material:
    """
    Create a Grease Pencil material with specified properties.
    """
    # Create material
    mat = bpy.data.materials.new(name=name)
    bpy.data.materials.create_gpencil_data(mat)
    
    # Configure grease pencil properties
    gp_mat = mat.grease_pencil
    
    # Stroke settings
    gp_mat.show_stroke = show_stroke
    gp_mat.color = stroke_color
    gp_mat.stroke_style = 'SOLID'
    gp_mat.pixel_size = pixel_size
    
    # Fill settings
    gp_mat.show_fill = show_fill
    gp_mat.fill_color = fill_color
    gp_mat.fill_style = 'SOLID'
    
    # Set drawing mode (LINE, DOTS, or BOX) - FIXED: was 'OPAQUE'
    gp_mat.mode = 'LINE'
    
    return mat

def get_or_create_material(
    gp_data: bpy.types.GreasePencilv3,
    name: str,
    **material_props
) -> Tuple[bpy.types.Material, MaterialIndex]:
    """
    Get existing material or create new one if it doesn't exist.
    Returns (material, material_index)
    """
    # Check if material already exists in the grease pencil object
    for i, mat_slot in enumerate(gp_data.materials):
        if mat_slot and mat_slot.name == name:
            return mat_slot, i
    
    # Check if material exists globally
    if name in bpy.data.materials:
        mat = bpy.data.materials[name]
        gp_data.materials.append(mat)
        return mat, len(gp_data.materials) - 1
    
    # Create new material
    mat = create_grease_pencil_material(name, **material_props)
    gp_data.materials.append(mat)
    return mat, len(gp_data.materials) - 1

def create_standard_materials(gp_data: bpy.types.GreasePencilv3) -> Dict[str, MaterialIndex]:
    """
    Create a set of standard materials for cartoon creation.
    Returns dictionary mapping material names to indices.
    """
    materials = {}
    
    # Black outline
    mat, idx = get_or_create_material(
        gp_data, "Black_Outline",
        stroke_color=(0.0, 0.0, 0.0, 1.0),
        fill_color=(0.0, 0.0, 0.0, 0.0),
        pixel_size=150.0,
        show_fill=False
    )
    materials["black_outline"] = idx
    
    # White fill
    mat, idx = get_or_create_material(
        gp_data, "White_Fill",
        stroke_color=(0.0, 0.0, 0.0, 1.0),
        fill_color=(1.0, 1.0, 1.0, 1.0),
        pixel_size=100.0
    )
    materials["white_fill"] = idx
    
    # Red fill
    mat, idx = get_or_create_material(
        gp_data, "Red_Fill",
        stroke_color=(0.8, 0.0, 0.0, 1.0),
        fill_color=(1.0, 0.2, 0.2, 1.0),
        pixel_size=100.0
    )
    materials["red_fill"] = idx
    
    # Blue fill
    mat, idx = get_or_create_material(
        gp_data, "Blue_Fill",
        stroke_color=(0.0, 0.0, 0.8, 1.0),
        fill_color=(0.2, 0.2, 1.0, 1.0),
        pixel_size=100.0
    )
    materials["blue_fill"] = idx
    
    # Yellow fill
    mat, idx = get_or_create_material(
        gp_data, "Yellow_Fill",
        stroke_color=(0.8, 0.8, 0.0, 1.0),
        fill_color=(1.0, 1.0, 0.2, 1.0),
        pixel_size=100.0
    )
    materials["yellow_fill"] = idx
    
    return materials

# ============================================================================
# LAYER MANAGEMENT
# ============================================================================

def create_layer(gp_data: bpy.types.GreasePencilv3, name: str, 
                opacity: float = 1.0, blend_mode: str = 'REGULAR') -> bpy.types.GreasePencilLayer:
    """Create a new grease pencil layer. FIXED: blend_mode 'NORMAL' -> 'REGULAR'"""
    layer = gp_data.layers.new(name)
    layer.opacity = opacity
    layer.blend_mode = blend_mode
    return layer

def get_or_create_layer(gp_data: bpy.types.GreasePencilv3, name: str) -> bpy.types.GreasePencilLayer:
    """Get existing layer or create new one."""
    for layer in gp_data.layers:
        if layer.name == name:
            return layer
    return create_layer(gp_data, name)

def clear_layer(layer: bpy.types.GreasePencilLayer) -> None:
    """Clear all frames from a layer."""
    layer.frames.clear()

# ============================================================================
# FRAME MANAGEMENT
# ============================================================================

def get_or_create_frame(layer: bpy.types.GreasePencilLayer, frame_number: int) -> bpy.types.GreasePencilFrame:
    """Get existing frame or create new one at specified frame number."""
    for frame in layer.frames:
        if frame.frame_number == frame_number:
            return frame
    return layer.frames.new(frame_number)

def create_frame_range(layer: bpy.types.GreasePencilLayer, start_frame: int, end_frame: int) -> List[bpy.types.GreasePencilFrame]:
    """Create frames for a range of frame numbers."""
    frames = []
    for frame_num in range(start_frame, end_frame + 1):
        frame = get_or_create_frame(layer, frame_num)
        frames.append(frame)
    return frames

def copy_frame(source_frame: bpy.types.GreasePencilFrame, 
               target_layer: bpy.types.GreasePencilLayer, 
               target_frame_number: int) -> bpy.types.GreasePencilFrame:
    """Copy a frame to another layer/frame number."""
    # This is a simplified version - full implementation would copy all stroke data
    target_frame = get_or_create_frame(target_layer, target_frame_number)
    # Note: Actual copying of stroke data would require more complex implementation
    return target_frame

# ============================================================================
# STROKE CREATION (MODERN API)
# ============================================================================

def create_stroke_with_attributes(
    drawing: bpy.types.GreasePencilDrawing,
    points: PointList,
    material_index: MaterialIndex = 0,
    is_cyclic: bool = False,
    line_width: float = 0.02,
    pressure: float = 1.0
) -> bool:
    """
    Create a stroke using the modern attributes API.
    Returns True if successful, False otherwise.
    """
    if not points:
        return False
    
    try:
        num_points = len(points)
        
        # Add stroke with specified number of points
        drawing.add_strokes([num_points])
        stroke_index = len(drawing.strokes) - 1
        
        # Get point indices for this stroke
        curve_offsets = drawing.curve_offsets
        start_point = curve_offsets[stroke_index].value
        
        # Set point positions
        if 'position' in drawing.attributes:
            for i, point in enumerate(points):
                point_index = start_point + i
                if point_index < len(drawing.attributes['position'].data):
                    drawing.attributes['position'].data[point_index].vector = point
        
        # Notify Blender that positions have changed
        drawing.tag_positions_changed()
        
        return True
        
    except Exception as e:
        print(f"Error creating stroke: {e}")
        return False

def create_multiple_strokes(
    drawing: bpy.types.GreasePencilDrawing,
    stroke_data: List[Dict[str, Any]]
) -> int:
    """
    Create multiple strokes at once.
    stroke_data: List of dicts with keys: 'points', 'material_index', 'is_cyclic', etc.
    Returns number of strokes successfully created.
    """
    created_count = 0
    
    for stroke_info in stroke_data:
        points = stroke_info.get('points', [])
        material_index = stroke_info.get('material_index', 0)
        is_cyclic = stroke_info.get('is_cyclic', False)
        line_width = stroke_info.get('line_width', 0.02)
        pressure = stroke_info.get('pressure', 1.0)
        
        if create_stroke_with_attributes(drawing, points, material_index, is_cyclic, line_width, pressure):
            created_count += 1
    
    return created_count

# ============================================================================
# DRAWING UTILITIES
# ============================================================================

def clear_frame_drawing(frame: bpy.types.GreasePencilFrame) -> None:
    """Clear all strokes from a frame's drawing."""
    if frame.drawing:
        frame.drawing.remove_strokes(list(range(len(frame.drawing.strokes))))

def get_frame_stroke_count(frame: bpy.types.GreasePencilFrame) -> int:
    """Get the number of strokes in a frame."""
    if frame.drawing:
        return len(frame.drawing.strokes)
    return 0

def get_frame_point_count(frame: bpy.types.GreasePencilFrame) -> int:
    """Get total number of points in all strokes of a frame."""
    if not frame.drawing:
        return 0
    
    total_points = 0
    if 'position' in frame.drawing.attributes:
        total_points = len(frame.drawing.attributes['position'].data)
    
    return total_points

# ============================================================================
# SCENE UTILITIES
# ============================================================================

def setup_grease_pencil_scene(
    resolution_x: int = 1920,
    resolution_y: int = 1080,
    frame_start: int = 1,
    frame_end: int = 72,
    fps: int = 24
) -> None:
    """Setup scene for grease pencil animation."""
    scene = bpy.context.scene
    
    # Animation settings
    scene.frame_start = frame_start
    scene.frame_end = frame_end
    scene.frame_set(frame_start)
    scene.render.fps = fps
    
    # Render settings
    scene.render.resolution_x = resolution_x
    scene.render.resolution_y = resolution_y
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    
    # Video output settings
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'

def setup_2d_camera(
    location: Point = (0, 0, 20),
    ortho_scale: float = 15.0,
    rotation: Tuple[float, float, float] = (0, 0, 0)
) -> bpy.types.Object:
    """
    Setup camera for 2D grease pencil work.
    Returns the camera object.
    """
    # Remove existing camera if it exists
    if 'Camera' in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects['Camera'], do_unlink=True)
    
    # Create new camera
    bpy.ops.object.camera_add(location=location)
    camera = bpy.context.object
    camera.name = "GP_Camera"
    camera.rotation_euler = rotation
    
    # Set to orthographic for true 2D look
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = ortho_scale
    
    # Set as active camera
    bpy.context.scene.camera = camera
    
    return camera

def create_grease_pencil_light(
    light_type: str = 'SUN',
    location: Point = (2, -5, 5),
    energy: float = 3.0,
    name: str = "GP_Light"
) -> bpy.types.Object:
    """Create appropriate lighting for grease pencil scenes."""
    bpy.ops.object.light_add(type=light_type, location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    return light

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def select_grease_pencil_object(gp_obj: bpy.types.Object) -> None:
    """Select and make active a grease pencil object."""
    bpy.ops.object.select_all(action='DESELECT')
    gp_obj.select_set(True)
    bpy.context.view_layer.objects.active = gp_obj

def get_grease_pencil_bounds(gp_obj: bpy.types.Object) -> Tuple[Point, Point]:
    """
    Get bounding box of grease pencil object.
    Returns (min_point, max_point) in world coordinates.
    """
    # This would require iterating through all strokes and points
    # Simplified implementation - would need to be expanded for production use
    bbox_corners = [gp_obj.matrix_world @ corner for corner in gp_obj.bound_box]
    
    min_x = min(corner[0] for corner in bbox_corners)
    min_y = min(corner[1] for corner in bbox_corners)
    min_z = min(corner[2] for corner in bbox_corners)
    max_x = max(corner[0] for corner in bbox_corners)
    max_y = max(corner[1] for corner in bbox_corners)
    max_z = max(corner[2] for corner in bbox_corners)
    
    return ((min_x, min_y, min_z), (max_x, max_y, max_z))

def render_grease_pencil_animation(output_path: str, start_frame: Optional[int] = None, 
                                 end_frame: Optional[int] = None) -> bool:
    """
    Render grease pencil animation to file.
    Returns True if successful.
    """
    try:
        scene = bpy.context.scene
        
        if start_frame is not None:
            scene.frame_start = start_frame
        if end_frame is not None:
            scene.frame_end = end_frame
        
        scene.render.filepath = output_path
        bpy.ops.render.render(animation=True)
        return True
        
    except Exception as e:
        print(f"Render failed: {e}")
        return False

# ============================================================================
# VERSION COMPATIBILITY HELPERS
# ============================================================================

def get_blender_version_info() -> Dict[str, Any]:
    """Get Blender version information for compatibility checks."""
    return {
        'version': bpy.app.version,
        'version_string': bpy.app.version_string,
        'version_tuple': bpy.app.version,
        'build_hash': getattr(bpy.app, 'build_hash', 'unknown'),
        'build_date': getattr(bpy.app, 'build_date', 'unknown')
    }

def check_grease_pencil_api_compatibility() -> Dict[str, bool]:
    """Check which Grease Pencil API features are available."""
    compatibility = {}
    
    # Check for modern Grease Pencil v3 API
    compatibility['has_grease_pencil_v3'] = hasattr(bpy.types, 'GreasePencilv3')
    compatibility['has_grease_pencil_drawing'] = hasattr(bpy.types, 'GreasePencilDrawing')
    compatibility['has_grease_pencil_layer'] = hasattr(bpy.types, 'GreasePencilLayer')
    compatibility['has_grease_pencil_frame'] = hasattr(bpy.types, 'GreasePencilFrame')
    
    # Check for legacy API
    compatibility['has_legacy_gpencil'] = hasattr(bpy.types, 'GPencilLayer')
    
    return compatibility

def print_grease_pencil_debug_info() -> None:
    """Print debug information about Grease Pencil API availability."""
    version_info = get_blender_version_info()
    compatibility = check_grease_pencil_api_compatibility()
    
    print("Grease Pencil API Debug Information:")
    print(f"  Blender Version: {version_info['version_string']}")
    print(f"  Version Tuple: {version_info['version_tuple']}")
    
    print("  API Compatibility:")
    for feature, available in compatibility.items():
        status = "✓" if available else "✗"
        print(f"    {status} {feature}")
    
    # List available GP-related types
    print("  Available GP Types:")
    gp_types = [attr for attr in dir(bpy.types) if 'grease' in attr.lower() or 'gpencil' in attr.lower()]
    for gp_type in sorted(gp_types):
        print(f"    - {gp_type}")

# ============================================================================
# SAFE API WRAPPERS
# ============================================================================

def safe_create_grease_pencil_object(name: str, location: Point = (0, 0, 0)) -> Tuple[Optional[bpy.types.Object], Optional[bpy.types.GreasePencilv3]]:
    """
    Safely create a Grease Pencil object with error handling.
    Returns (object, data) or (None, None) if failed.
    """
    try:
        return create_grease_pencil_object(name, location)
    except Exception as e:
        print(f"Failed to create Grease Pencil object '{name}': {e}")
        return None, None

def safe_create_stroke(
    drawing: bpy.types.GreasePencilDrawing,
    points: PointList,
    material_index: MaterialIndex = 0,
    is_cyclic: bool = False,
    line_width: float = 0.02
) -> bool:
    """
    Safely create a stroke with comprehensive error handling.
    """
    if not points:
        print("Warning: Attempted to create stroke with no points")
        return False
    
    try:
        return create_stroke_with_attributes(drawing, points, material_index, is_cyclic, line_width)
    except Exception as e:
        print(f"Failed to create stroke: {e}")
        print(f"  Points count: {len(points)}")
        print(f"  Material index: {material_index}")
        print(f"  Is cyclic: {is_cyclic}")
        return False