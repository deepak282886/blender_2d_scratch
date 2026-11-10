"""
color_fixed_scene.py - Create a cartoon scene with proper color display

This script creates a dynamic cartoon scene with multiple characters and focuses
on ensuring that colors display correctly in Blender.

Run with: blender --background --python color_fixed_scene.py
"""

import bpy
import math
import random
import os
import sys
from typing import Dict, List, Tuple, Any

# Ensure Python can find our modules
def setup_python_path():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)

setup_python_path()

# Import our cartoon library modules
try:
    # Import modules with error handling
    from point_utils import translate_points, scale_points, rotate_points_2d
    print("✓ Imported point_utils")
    
    from base_shapes import create_circle, create_rectangle, create_ellipse
    print("✓ Imported base_shapes")
    
    from shape_modifiers import apply_squash_stretch, apply_corner_rounding, apply_taper
    print("✓ Imported shape_modifiers")
    
    from grease_pencil_utils import (
        create_grease_pencil_object, create_layer, get_or_create_frame,
        create_stroke_with_attributes, create_standard_materials,
        get_or_create_material, create_grease_pencil_material
    )
    print("✓ Imported grease_pencil_utils")
    
    from character_builder import (
        CharacterSpec, CharacterBuilder, create_character, 
        create_character_from_description
    )
    print("✓ Imported character_builder")
    
except ImportError as e:
    print(f"ERROR: Failed to import required modules: {e}")
    print("Make sure all the cartoon library modules are in the same directory as this script.")
    sys.exit(1)

# ============================================================================
# SCENE CONFIGURATION
# ============================================================================

# Scene settings
SCENE_NAME = "Cartoon Park"
SCENE_WIDTH = 12.0
SCENE_HEIGHT = 8.0

# Character positions - adjusted for top-down view
CHARACTER_POSITIONS = [
    (-4.0, 0.0, 0.1),    # Left side
    (0.0, -0.5, 0.1),    # Center
    (4.0, 0.0, 0.1),     # Right side
    (-2.0, -1.0, 0.1),   # Front left
    (2.0, -1.0, 0.1),    # Front right
]

# Color palettes with vibrant colors
COLOR_PALETTE = {
    'sky': (0.529, 0.808, 0.922, 1.0),      # Bright blue
    'grass': (0.486, 0.733, 0.372, 1.0),    # Green
    'path': (0.8, 0.7, 0.5, 1.0),           # Tan
    'sun': (1.0, 0.843, 0.0, 1.0),          # Yellow
    'tree_trunk': (0.545, 0.271, 0.075, 1.0),  # Brown
    'tree_leaves': (0.133, 0.545, 0.133, 1.0),  # Forest green
    'outline': (0.0, 0.0, 0.0, 1.0),        # Black
    'clouds': (1.0, 1.0, 1.0, 1.0),         # White
    'bench': (0.4, 0.2, 0.0, 1.0),          # Dark brown
    'flowers': [(1.0, 0.0, 0.0, 1.0),       # Red
                (1.0, 0.5, 0.7, 1.0),       # Pink
                (0.5, 0.0, 0.5, 1.0),       # Purple
                (1.0, 0.8, 0.0, 1.0)]       # Gold
}

# ============================================================================
# SCENE CREATION FUNCTIONS
# ============================================================================

def setup_blender_scene():
    """Set up the Blender scene with proper settings."""
    print("Setting up Blender scene...")
    
    # Clear existing scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    
    # Set up scene properties
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    
    # Setup render settings
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    
    # Try to set render engine
    try:
        render_engines = []
        for engine in scene.render.bl_rna.properties['engine'].enum_items:
            render_engines.append(engine.identifier)
        
        if 'BLENDER_EEVEE_NEXT' in render_engines:
            scene.render.engine = 'BLENDER_EEVEE_NEXT'
        elif 'CYCLES' in render_engines:
            scene.render.engine = 'CYCLES'
        elif render_engines:
            scene.render.engine = render_engines[0]  # Use first available
        
        print(f"Using render engine: {scene.render.engine}")
    except Exception as e:
        print(f"Warning: Could not set render engine: {e}")
    
    # Set up camera for top-down 2D view
    bpy.ops.object.camera_add(location=(0, 0, 12))
    camera = bpy.context.object
    camera.name = "Scene_Camera"
    camera.rotation_euler = (0, 0, 0)  # Top-down view
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = SCENE_WIDTH * 1.2  # Wider view
    scene.camera = camera
    
    # Set up simple lighting
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
    sun = bpy.context.object
    sun.name = "Main_Light"
    sun.data.energy = 2.0
    sun.rotation_euler = (0, 0, 0)  # Light from top
    
    # Set viewport shading
    try:
        for area in bpy.context.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'MATERIAL'
    except Exception as e:
        print(f"Warning: Could not set viewport shading: {e}")
    
    # Enable Z pass and combined pass for proper rendering
    for view_layer in scene.view_layers:
        view_layer.use_pass_z = True
        view_layer.use_pass_combined = True
    
    print("✓ Scene setup complete")
    return scene

def create_simple_colorful_scene(gp_obj, gp_data, materials):
    """Create a simple scene with vivid colors to test color display."""
    print("Creating colorful test scene...")
    
    # Create a layer for our test shapes
    test_layer = create_layer(gp_data, "ColorTest")
    test_frame = get_or_create_frame(test_layer, 1)
    
    if not test_frame or not test_frame.drawing:
        print("ERROR: Could not create test frame or drawing.")
        return
    
    # Create a simple sky background
    sky_points = create_rectangle(
        (0, 0, -0.1),  # Slightly behind everything
        SCENE_WIDTH * 1.5,
        SCENE_HEIGHT * 1.5
    )
    
    create_stroke_with_attributes(
        test_frame.drawing,
        sky_points,
        materials.get('sky', 0),
        True,  # Cyclic
        line_width=0  # No outline - fill only
    )
    
    # Create a ground rectangle
    ground_points = create_rectangle(
        (0, -3, -0.05),
        SCENE_WIDTH * 1.5,
        SCENE_HEIGHT * 0.7
    )
    
    create_stroke_with_attributes(
        test_frame.drawing,
        ground_points,
        materials.get('grass', 0),
        True,  # Cyclic
        line_width=0  # No outline - fill only
    )
    
    # Create a sun circle
    sun_points = create_circle(
        (SCENE_WIDTH/3, SCENE_HEIGHT/3, 0),
        1.2,
        20
    )
    
    create_stroke_with_attributes(
        test_frame.drawing,
        sun_points,
        materials.get('sun', 0),
        True,  # Cyclic
        line_width=0  # No outline - fill only
    )
    
    # Create sample circles with all available colors
    x_pos = -SCENE_WIDTH/3
    y_pos = 0
    
    for color_name, color_idx in materials.items():
        if color_name == 'flowers':
            continue  # Skip the flowers list
            
        circle_points = create_circle(
            (x_pos, y_pos, 0),
            0.8,
            16
        )
        
        create_stroke_with_attributes(
            test_frame.drawing,
            circle_points,
            color_idx,
            True,  # Cyclic
            line_width=0  # No outline - fill only
        )
        
        x_pos += 2.0  # Space out the circles
    
    # Create flower sample circles
    y_pos = -2.0
    x_pos = -SCENE_WIDTH/3
    
    if isinstance(materials.get('flowers', None), list):
        for flower_color_idx in materials['flowers']:
            circle_points = create_circle(
                (x_pos, y_pos, 0),
                0.8,
                16
            )
            
            create_stroke_with_attributes(
                test_frame.drawing,
                circle_points,
                flower_color_idx,
                True,  # Cyclic
                line_width=0  # No outline - fill only
            )
            
            x_pos += 2.0  # Space out the circles
    
    print("✓ Created colorful test scene")

def create_character_lineup(gp_obj, gp_data, materials):
    """Create a simple character lineup to test coloring."""
    print("Creating character lineup...")
    
    characters = []
    
    try:
        # Happy child character (center)
        child = create_character_from_description(
            "A cheerful child with big eyes and a wide smile, wearing colorful clothes",
            name="Happy Child",
            center=CHARACTER_POSITIONS[1]
        )
        characters.append({"data": child, "name": "Happy Child"})
        print("✓ Created Happy Child character")
        
        # Dog character (right)
        dog = create_character(
            name="Playful Dog",
            character_type='animal',
            personality_traits=['playful', 'friendly'],
            age_group='adult',
            style='cartoon',
            expression='happy',
            center=CHARACTER_POSITIONS[2]
        )
        characters.append({"data": dog, "name": "Playful Dog"})
        print("✓ Created Dog character")
        
    except Exception as e:
        print(f"WARNING: Error creating characters: {e}")
    
    return characters

def create_simple_scene():
    """Create a simple scene focused on displaying colors correctly."""
    # Setup Blender scene
    scene = setup_blender_scene()
    
    # Create main Grease Pencil object
    print("Creating Grease Pencil object...")
    gp_obj, gp_data = create_grease_pencil_object("ColorTest_Scene")
    
    if not gp_obj or not gp_data:
        print("ERROR: Failed to create Grease Pencil object. Aborting.")
        return {"scene": scene, "gp_object": None}
    
    print("✓ Created Grease Pencil object")
    
    # Create standard materials
    print("Creating materials...")
    material_ids = {}
    
    # Create standard materials first
    std_materials = create_standard_materials(gp_data)
    material_ids.update(std_materials)
    
    # Add custom materials for our scene
    for name, color in COLOR_PALETTE.items():
        if name == 'flowers':
            # Flowers are a list of colors, handle separately
            continue
            
        try:
            mat, idx = get_or_create_material(
                gp_data,
                f"Material_{name}",
                stroke_color=color,
                fill_color=color,
                show_fill=True,
                pixel_size=100.0  # Make stroke thickness more visible
            )
            material_ids[name] = idx
            
            # Ensure material is set to show fill
            if mat and mat.grease_pencil:
                mat.grease_pencil.show_fill = True
                mat.grease_pencil.fill_style = 'SOLID'
                mat.grease_pencil.fill_color = color
                mat.grease_pencil.mode = 'LINE'  # FIXED: use valid mode
            
        except Exception as e:
            print(f"WARNING: Error creating material '{name}': {e}")
            material_ids[name] = 0
    
    # Add flower materials
    flower_indices = []
    for i, flower_color in enumerate(COLOR_PALETTE['flowers']):
        try:
            mat, idx = get_or_create_material(
                gp_data,
                f"Material_flower_{i}",
                stroke_color=flower_color,
                fill_color=flower_color,
                show_fill=True
            )
            
            # Ensure material is set to show fill
            if mat and mat.grease_pencil:
                mat.grease_pencil.show_fill = True
                mat.grease_pencil.fill_style = 'SOLID'
                mat.grease_pencil.fill_color = flower_color
            
            flower_indices.append(idx)
            
        except Exception as e:
            print(f"WARNING: Error creating flower material {i}: {e}")
            flower_indices.append(0)
    
    material_ids['flowers'] = flower_indices
    print(f"✓ Created {len(material_ids)} materials")
    
    # Create a simple test scene with color samples
    create_simple_colorful_scene(gp_obj, gp_data, material_ids)
    
    # Create character lineup
    characters = create_character_lineup(gp_obj, gp_data, material_ids)
    
    # Create a script that automatically sets up the view when the file is opened
    create_startup_script()
    
    print("✓ Scene creation complete!")
    return {
        "scene": scene,
        "gp_object": gp_obj,
        "characters": characters
    }

def create_startup_script():
    """Create a startup script that automatically configures view settings when the file is opened."""
    try:
        # Create a text block with Python code
        startup_script = bpy.data.texts.new("startup_configuration.py")
        
        # Write Python code to configure the view settings
        startup_script.write("""
import bpy

def setup_proper_view():
    # Try to set material preview mode
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    # Set shading to Material Preview
                    space.shading.type = 'MATERIAL'
                    space.shading.use_scene_lights = True
                    space.shading.use_scene_world = True
                    
                    # Make sure we can see Grease Pencil objects
                    space.overlay.show_overlays = True
                    space.overlay.show_look_dev = True
                    
                    # Set to top view
                    region_3d = space.region_3d
                    region_3d.view_perspective = 'ORTHO'
                    region_3d.view_rotation.w = 1.0
                    region_3d.view_rotation.x = 0.0
                    region_3d.view_rotation.y = 0.0
                    region_3d.view_rotation.z = 0.0
    
    # Enable Z pass and combined pass
    for view_layer in bpy.context.scene.view_layers:
        view_layer.use_pass_z = True
        view_layer.use_pass_combined = True
    
    print("View settings configured for proper Grease Pencil display")

# Run the setup function
setup_proper_view()
""")
        
        # Set it to register as a startup script
        bpy.app.handlers.load_post.append(lambda _: exec(startup_script.as_string()))
        
        print("✓ Created startup configuration script")
    except Exception as e:
        print(f"Warning: Could not create startup script: {e}")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function."""
    print("Creating color test scene...")
    
    # Create simple scene
    scene_data = create_simple_scene()
    
    # Save the file
    output_path = os.path.join(os.path.expanduser("~"), "color_test_scene.blend")
    bpy.ops.wm.save_as_mainfile(filepath=output_path)
    
    print(f"Scene created successfully!")
    print(f"File saved to: {output_path}")
    
    print("\nTo view the scene with colors:")
    print("1. Open the saved .blend file in Blender")
    print("2. If colors aren't visible, try these steps:")
    print("   a. In 3D Viewport header, click the shading dropdown and select 'Material Preview'")
    print("   b. Press 'Z' and select 'Material Preview' from the pie menu")
    print("   c. Go to Render Properties (printer icon) and ensure engine is set to 'Eevee' or 'Cycles'")
    print("   d. In the 3D Viewport, press N to open the sidebar and enable 'Overlays'")
    print("   e. Try running the View menu → Viewport Render Animation")
    print("\nThe script has created a test scene with color samples to help troubleshoot the color display issues.")

if __name__ == "__main__":
    main()