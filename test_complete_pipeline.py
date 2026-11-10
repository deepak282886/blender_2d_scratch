"""
test_complete_pipeline.py - Complete Pipeline Test

Tests the entire pipeline from geometry instructions to final MP4 render.
This simulates what the LLM would output and tests all modules working together.

Pipeline: Instructions -> Executor -> Assembler -> Scene Builder -> MP4
"""

import sys
import os
from pathlib import Path

# Add the current directory (where this script is located) to Python path
CURRENT_DIR = Path(__file__).parent.absolute()
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

# Add the absolute path of the base_files directory to Python path
BASE_FILES_DIR = CURRENT_DIR / "base_files"

if BASE_FILES_DIR.exists():
    base_files_path = str(BASE_FILES_DIR.resolve())
    if base_files_path not in sys.path:
        sys.path.append(base_files_path)
else:
    print(f"Warning: base_files directory not found at: {BASE_FILES_DIR}")
    print("Make sure you have the base_files folder with all 7 base library files")

import time
from typing import List, Dict, Any

# Import our modules
try:
    from instruction_executor import execute_geometry_instructions, ComponentResult
    print("✓ Successfully imported instruction_executor")
except ImportError as e:
    print(f"✗ Failed to import instruction_executor: {e}")
    print(f"Current directory: {CURRENT_DIR}")
    print(f"Python path: {sys.path}")
    sys.exit(1)

try:
    from component_assembler import assemble_components, SpatialRelationship, AssemblyConstraint, AssembledAsset
    print("✓ Successfully imported component_assembler")
except ImportError as e:
    print(f"✗ Failed to import component_assembler: {e}")
    sys.exit(1)

try:
    from scene_builder import build_and_render_scene, SceneMetadata
    print("✓ Successfully imported scene_builder")
except ImportError as e:
    print(f"✗ Failed to import scene_builder: {e}")
    sys.exit(1)

def test_simple_throne():
    """Test creating a simple throne from instructions to final render."""
    
    print("\n" + "="*60)
    print("TESTING: Simple Throne Creation Pipeline")
    print("="*60)
    
    # Step 1: Define geometry instructions (what LLM would output)
    print("\n1. Creating geometry instructions...")
    
    throne_instructions = [
        {
            'name': 'throne_seat',
            'base_shape': 'rectangle',
            'dimensions': {'width': 2.0, 'height': 0.2, 'center': (0, 0, 0)},
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.1},
                {'type': 'sketchy_style', 'roughness': 0.02}
            ],
            'material': 'dark_wood',
            'position': [0, 0, 0],
            'instances': 1
        },
        {
            'name': 'throne_backrest',
            'base_shape': 'rectangle',
            'dimensions': {'width': 1.8, 'height': 3.0, 'center': (0, 0, 0)},
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.05},
                {'type': 'taper', 'factor': 0.9, 'axis': 'y', 'direction': 'top'}
            ],
            'material': 'dark_wood',
            'position': [0, 1.6, -0.5],
            'instances': 1
        },
        {
            'name': 'throne_cushion',
            'base_shape': 'ellipse',
            'dimensions': {'width': 1.6, 'height': 1.4, 'center': (0, 0, 0)},
            'modifiers': [
                {'type': 'squash_stretch', 'y_scale': 1.3}
            ],
            'material': 'red_velvet',
            'position': [0, 0.2, 0],
            'instances': 1
        },
        {
            'name': 'golden_studs',
            'base_shape': 'circle',
            'dimensions': {'radius': 0.05, 'center': (0, 0, 0)},
            'modifiers': [
                {'type': 'clean_vector_style'}
            ],
            'material': 'gold',
            'position': [0, 0, 0],
            'instances': 8,
            'pattern': 'circular',
            'radius': 1.2
        }
    ]
    
    print(f"   Created {len(throne_instructions)} instruction sets")
    
    # Step 2: Execute geometry instructions
    print("\n2. Executing geometry instructions...")
    
    try:
        components = execute_geometry_instructions(
            throne_instructions,
            global_context={'style': 'cartoon', 'scale': 1.0}
        )
        print(f"   ✓ Successfully created {len(components)} components")
        
        for comp in components:
            print(f"     - {comp.name}: {comp.material} at {comp.position}")
            
    except Exception as e:
        print(f"   ✗ Geometry execution failed: {e}")
        return False
    
    # Step 3: Define spatial relationships
    print("\n3. Defining spatial relationships...")
    
    relationships = [
        SpatialRelationship(
            type="attach_to",
            source_component="throne_backrest",
            target_component="throne_seat",
            parameters={
                "attachment_point": "center",
                "side": "back",
                "offset": [0, 0, -0.5]
            }
        ),
        SpatialRelationship(
            type="attach_to", 
            source_component="throne_cushion",
            target_component="throne_seat",
            parameters={
                "attachment_point": "center",
                "side": "top",
                "offset": [0, 0.15, 0]
            }
        ),
        SpatialRelationship(
            type="distribute_along",
            source_component="golden_studs",
            target_component="throne_backrest",
            parameters={
                "type": "circular",
                "count": 8,
                "radius": 1.2
            }
        )
    ]
    
    print(f"   Created {len(relationships)} spatial relationships")
    
    # Step 4: Define assembly constraints  
    print("\n4. Defining assembly constraints...")
    
    constraints = [
        AssemblyConstraint(
            type="no_overlap",
            components=["throne_seat", "throne_backrest", "throne_cushion"],
            parameters={"min_separation": 0.02}
        ),
        AssemblyConstraint(
            type="stay_within_bounds",
            components=["throne_seat", "throne_backrest", "throne_cushion", "golden_studs"],
            parameters={"bounds": ((-5, -5, -5), (5, 5, 5))}
        )
    ]
    
    print(f"   Created {len(constraints)} assembly constraints")
    
    # Step 5: Assemble components
    print("\n5. Assembling components...")
    
    try:
        assembled_throne = assemble_components(
            components=components,
            relationships=relationships,
            constraints=constraints,
            asset_name="Royal_Throne_v1"
        )
        
        print(f"   ✓ Successfully assembled: {assembled_throne.name}")
        print(f"     - Components: {len(assembled_throne.components)}")
        print(f"     - Relationships applied: {assembled_throne.metadata.get('successful_relationships', 0)}")
        print(f"     - Constraint violations: {len(assembled_throne.metadata.get('constraint_violations', []))}")
        print(f"     - Global bounds: {assembled_throne.global_bounds}")
        
    except Exception as e:
        print(f"   ✗ Assembly failed: {e}")
        return False
    
    # Step 6: Build and render scene
    print("\n6. Building and rendering scene...")
    
    try:
        timestamp = int(time.time())
        output_path = f"test_throne_{timestamp}.mp4"
        
        scene_metadata = build_and_render_scene(
            assets=[assembled_throne],
            output_path=output_path,
            layout='grid',
            resolution=(1280, 720),
            frame_count=72,  # 3 seconds at 24fps
            scene_name="Test_Throne_Scene"
        )
        
        print(f"   ✓ Scene built and rendered successfully!")
        print(f"     - Output file: {scene_metadata.output_file}")
        print(f"     - Blender file: {scene_metadata.blender_file}")
        print(f"     - Render time: {scene_metadata.render_time:.2f} seconds")
        print(f"     - Total components: {scene_metadata.total_components}")
        print(f"     - Scene bounds: {scene_metadata.scene_bounds}")
        
        return True
        
    except Exception as e:
        print(f"   ✗ Scene building/rendering failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_multiple_objects():
    """Test creating multiple objects in a scene."""
    
    print("\n" + "="*60)
    print("TESTING: Multiple Objects Scene")
    print("="*60)
    
    # Create instructions for a table and chair
    print("\n1. Creating table and chair instructions...")
    
    furniture_instructions = [
        # Table
        {
            'name': 'table_top',
            'base_shape': 'rectangle',
            'dimensions': {'width': 3.0, 'height': 0.1, 'center': (0, 0, 0)},
            'modifiers': [{'type': 'corner_rounding', 'radius': 0.05}],
            'material': 'dark_wood',
            'position': [0, 1.5, 0],
            'instances': 1
        },
        {
            'name': 'table_legs',
            'base_shape': 'rectangle',
            'dimensions': {'width': 0.1, 'height': 1.5, 'center': (0, 0, 0)},
            'modifiers': [],
            'material': 'dark_wood',
            'position': [0, 0.75, 0],
            'instances': 4,
            'pattern': 'rectangular_corners',
            'spacing': 2.5
        },
        # Chair
        {
            'name': 'chair_seat',
            'base_shape': 'rectangle',
            'dimensions': {'width': 1.0, 'height': 0.1, 'center': (0, 0, 0)},
            'modifiers': [{'type': 'corner_rounding', 'radius': 0.03}],
            'material': 'dark_wood',
            'position': [4, 0.8, 0],
            'instances': 1
        },
        {
            'name': 'chair_back',
            'base_shape': 'rectangle',
            'dimensions': {'width': 0.9, 'height': 1.2, 'center': (0, 0, 0)},
            'modifiers': [],
            'material': 'dark_wood',
            'position': [4, 1.4, -0.4],
            'instances': 1
        }
    ]
    
    print(f"   Created {len(furniture_instructions)} instruction sets")
    
    # Execute instructions
    print("\n2. Executing instructions...")
    
    try:
        components = execute_geometry_instructions(furniture_instructions)
        print(f"   ✓ Created {len(components)} components")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        return False
    
    # Create two separate assets
    print("\n3. Creating separate table and chair assets...")
    
    try:
        # Table components
        table_components = [comp for comp in components if 'table' in comp.name]
        table_relationships = [
            SpatialRelationship(
                type="attach_to",
                source_component="table_legs",
                target_component="table_top",
                parameters={"side": "bottom", "offset": [0, -0.8, 0]}
            )
        ]
        
        table_asset = assemble_components(
            components=table_components,
            relationships=table_relationships,
            asset_name="Dining_Table"
        )
        
        # Chair components  
        chair_components = [comp for comp in components if 'chair' in comp.name]
        chair_relationships = [
            SpatialRelationship(
                type="attach_to",
                source_component="chair_back",
                target_component="chair_seat",
                parameters={"side": "back", "offset": [0, 0, -0.4]}
            )
        ]
        
        chair_asset = assemble_components(
            components=chair_components,
            relationships=chair_relationships,
            asset_name="Dining_Chair"
        )
        
        print(f"   ✓ Created table and chair assets")
        
    except Exception as e:
        print(f"   ✗ Asset creation failed: {e}")
        return False
    
    # Render scene with both assets
    print("\n4. Rendering scene with both assets...")
    
    try:
        timestamp = int(time.time())
        output_path = f"test_furniture_{timestamp}.mp4"
        
        scene_metadata = build_and_render_scene(
            assets=[table_asset, chair_asset],
            output_path=output_path,
            layout='line',
            resolution=(1920, 1080),
            frame_count=120,
            scene_name="Furniture_Scene"
        )
        
        print(f"   ✓ Multi-asset scene rendered: {scene_metadata.output_file}")
        return True
        
    except Exception as e:
        print(f"   ✗ Multi-asset rendering failed: {e}")
        return False

def test_base_shapes():
    """Test various base shapes to ensure geometry creation works."""
    
    print("\n" + "="*60)
    print("TESTING: Base Shape Variety")
    print("="*60)
    
    shape_instructions = [
        {
            'name': 'test_circle',
            'base_shape': 'circle',
            'dimensions': {'radius': 1.0, 'segments': 16},
            'material': 'red_velvet',
            'position': [-4, 0, 0]
        },
        {
            'name': 'test_triangle',
            'base_shape': 'triangle',
            'dimensions': {'base_width': 2.0, 'height': 1.5, 'direction': 'up'},
            'material': 'gold',
            'position': [-2, 0, 0]
        },
        {
            'name': 'test_star',
            'base_shape': 'star',
            'dimensions': {'outer_radius': 1.0, 'inner_radius': 0.5, 'points': 5},
            'material': 'gold',
            'position': [0, 0, 0]
        },
        {
            'name': 'test_heart',
            'base_shape': 'heart',
            'dimensions': {'size': 1.0},
            'material': 'red_velvet',
            'position': [2, 0, 0]
        },
        {
            'name': 'test_spiral',
            'base_shape': 'spiral',
            'dimensions': {'start_radius': 0.1, 'end_radius': 1.5, 'turns': 3.0, 'segments': 50},
            'material': 'gold',
            'position': [4, 0, 0]
        }
    ]
    
    print(f"\n1. Testing {len(shape_instructions)} different base shapes...")
    
    try:
        components = execute_geometry_instructions(shape_instructions)
        print(f"   ✓ All shapes created successfully")
        
        # Create simple asset with no relationships
        shapes_asset = assemble_components(
            components=components,
            relationships=[],
            asset_name="Shape_Gallery"
        )
        
        # Render
        timestamp = int(time.time())
        output_path = f"test_shapes_{timestamp}.mp4"
        
        scene_metadata = build_and_render_scene(
            assets=[shapes_asset],
            output_path=output_path,
            layout='line',
            resolution=(1920, 1080),
            frame_count=96,
            scene_name="Shape_Gallery"
        )
        
        print(f"   ✓ Shape gallery rendered: {scene_metadata.output_file}")
        return True
        
    except Exception as e:
        print(f"   ✗ Shape testing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_style_modifiers():
    """Test different style modifiers."""
    
    print("\n" + "="*60)
    print("TESTING: Style Modifiers")
    print("="*60)
    
    style_instructions = [
        {
            'name': 'clean_rectangle',
            'base_shape': 'rectangle',
            'dimensions': {'width': 1.5, 'height': 1.0},
            'modifiers': [{'type': 'clean_vector_style'}],
            'material': 'dark_wood',
            'position': [-3, 0, 0]
        },
        {
            'name': 'sketchy_rectangle',
            'base_shape': 'rectangle', 
            'dimensions': {'width': 1.5, 'height': 1.0},
            'modifiers': [{'type': 'sketchy_style', 'roughness': 0.05}],
            'material': 'dark_wood',
            'position': [-1, 0, 0]
        },
        {
            'name': 'wobbly_rectangle',
            'base_shape': 'rectangle',
            'dimensions': {'width': 1.5, 'height': 1.0},
            'modifiers': [{'type': 'wobbly_style', 'frequency': 4.0, 'amplitude': 0.08}],
            'material': 'dark_wood',
            'position': [1, 0, 0]
        },
        {
            'name': 'rounded_rectangle',
            'base_shape': 'rectangle',
            'dimensions': {'width': 1.5, 'height': 1.0},
            'modifiers': [{'type': 'corner_rounding', 'radius': 0.3}],
            'material': 'dark_wood', 
            'position': [3, 0, 0]
        }
    ]
    
    print(f"\n1. Testing {len(style_instructions)} different style modifiers...")
    
    try:
        components = execute_geometry_instructions(style_instructions)
        
        styles_asset = assemble_components(
            components=components,
            relationships=[],
            asset_name="Style_Comparison"
        )
        
        timestamp = int(time.time())
        output_path = f"test_styles_{timestamp}.mp4"
        
        scene_metadata = build_and_render_scene(
            assets=[styles_asset],
            output_path=output_path,
            layout='line',
            resolution=(1920, 1080),
            frame_count=120,
            scene_name="Style_Comparison"
        )
        
        print(f"   ✓ Style comparison rendered: {scene_metadata.output_file}")
        return True
        
    except Exception as e:
        print(f"   ✗ Style testing failed: {e}")
        return False

def run_all_tests():
    """Run all tests and report results."""
    
    print("🚀 STARTING COMPLETE PIPELINE TESTS")
    print("="*80)
    
    tests = [
        ("Simple Throne Creation", test_simple_throne),
        ("Multiple Objects Scene", test_multiple_objects), 
        ("Base Shape Variety", test_base_shapes),
        ("Style Modifiers", test_style_modifiers)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running: {test_name}")
        try:
            success = test_func()
            results.append((test_name, success))
            if success:
                print(f"✅ {test_name}: PASSED")
            else:
                print(f"❌ {test_name}: FAILED")
        except Exception as e:
            print(f"❌ {test_name}: CRASHED - {e}")
            results.append((test_name, False))
    
    # Final report
    print("\n" + "="*80)
    print("📊 FINAL TEST RESULTS")
    print("="*80)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if success:
            passed += 1
    
    print(f"\n🎯 SUMMARY: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Pipeline is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the logs above for details.")
    
    return passed == total

if __name__ == "__main__":
    print("Complete Pipeline Test Suite")
    print("Testing: Instructions -> Executor -> Assembler -> Scene Builder -> MP4")
    
    # Check if running in Blender
    try:
        import bpy
        print(f"✓ Running in Blender {bpy.app.version_string}")
        blender_available = True
    except ImportError:
        print("⚠️  Running outside Blender - some features will be mocked")
        blender_available = False
    
    # Check base files
    if not BASE_FILES_DIR.exists():
        print("❌ base_files directory not found!")
        print("Please create base_files/ folder with:")
        print("  - point_utils.py")
        print("  - base_shapes.py") 
        print("  - shape_modifiers.py")
        print("  - head_shapes.py")
        print("  - facial_features.py")
        print("  - body_parts.py")
        print("  - grease_pencil_utils.py")
        sys.exit(1)
    
    # Run tests
    success = run_all_tests()
    
    if success:
        print("\n🎬 Ready for production! Your pipeline works end-to-end.")
        sys.exit(0)
    else:
        print("\n🔧 Some issues need fixing before production use.")
        sys.exit(1)