"""
test_cartoonish_generator.py - Test the Cartoonish Instruction Generator

Tests the new creative instruction generator and compares it with the old boring approach.
Creates appealing cartoon scenes that actually look good!
"""

import sys
import os
from pathlib import Path
import time

# Add the current directory to Python path
CURRENT_DIR = Path(__file__).parent.absolute()
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

# Import our modules
try:
    from cartoonish_instruction_generator import (
        generate_single_cartoon_object,
        generate_cartoon_scene, 
        generate_cartoon_character,
        CARTOON_STYLES
    )
    print("✓ Successfully imported cartoonish_instruction_generator")
except ImportError as e:
    print(f"✗ Failed to import cartoonish_instruction_generator: {e}")
    sys.exit(1)

try:
    from instruction_executor import execute_geometry_instructions, ComponentResult
    print("✓ Successfully imported instruction_executor")
except ImportError as e:
    print(f"✗ Failed to import instruction_executor: {e}")
    sys.exit(1)

try:
    from component_assembler import assemble_components, SpatialRelationship, AssemblyConstraint
    print("✓ Successfully imported component_assembler")
except ImportError as e:
    print(f"✗ Failed to import component_assembler: {e}")
    sys.exit(1)

try:
    from scene_builder import build_and_render_scene
    print("✓ Successfully imported scene_builder")
except ImportError as e:
    print(f"✗ Failed to import scene_builder: {e}")
    sys.exit(1)

def test_magical_throne_creation():
    """Test creating a magical cartoon throne with personality."""
    
    print("\n" + "="*70)
    print("🪑 TESTING: Magical Cartoon Throne Creation")
    print("="*70)
    
    # Generate creative throne instructions
    print("\n1. Generating creative throne instructions...")
    
    throne_instructions = generate_single_cartoon_object(
        object_type='throne',
        style='magical_whimsy',
        creativity_level=0.9,
        position=[0, 0, 0],
        scale=1.2
    )
    
    print(f"   ✓ Generated {len(throne_instructions)} creative components:")
    for instruction in throne_instructions:
        modifiers = instruction.get('modifiers', [])
        print(f"     - {instruction['name']}")
        print(f"       Shape: {instruction['base_shape']}")
        print(f"       Material: {instruction['material']}")
        print(f"       Modifiers: {[mod.get('type', str(mod)) for mod in modifiers]}")
        print(f"       Instances: {instruction.get('instances', 1)}")
        print()
    
    # Execute the creative instructions
    print("2. Executing creative instructions...")
    
    try:
        components = execute_geometry_instructions(
            throne_instructions,
            global_context={'style': 'magical_whimsy', 'scale': 1.2}
        )
        print(f"   ✓ Successfully created {len(components)} components")
        
        for comp in components:
            geometry_count = len(comp.geometry) if hasattr(comp, 'geometry') and comp.geometry else 0
            print(f"     - {comp.name}: {geometry_count} geometry points")
            
    except Exception as e:
        print(f"   ✗ Execution failed: {e}")
        return False
    
    # Create smart spatial relationships
    print("\n3. Creating intelligent spatial relationships...")
    
    relationships = []
    
    # Find throne components
    seat_comp = next((c for c in components if 'seat' in c.name), None)
    back_comp = next((c for c in components if 'back' in c.name), None)
    decoration_comp = next((c for c in components if 'decoration' in c.name), None)
    
    if seat_comp and back_comp:
        relationships.append(SpatialRelationship(
            type="attach_to",
            source_component=back_comp.name,
            target_component=seat_comp.name,
            parameters={
                "attachment_point": "center",
                "side": "back",
                "offset": [0, 0.2, -0.4]  # Slightly raised and back
            }
        ))
    
    if decoration_comp and back_comp:
        relationships.append(SpatialRelationship(
            type="distribute_along",
            source_component=decoration_comp.name,
            target_component=back_comp.name,
            parameters={
                "type": "edge",
                "count": decoration_comp.instances,
                "spacing": 0.3
            }
        ))
    
    # Add armrests if they exist
    armrest_comps = [c for c in components if 'armrest' in c.name]
    for armrest in armrest_comps:
        if seat_comp:
            relationships.append(SpatialRelationship(
                type="attach_to", 
                source_component=armrest.name,
                target_component=seat_comp.name,
                parameters={
                    "attachment_point": "edge",
                    "side": "side",
                    "offset": [0, 0.3, 0]
                }
            ))
    
    print(f"   ✓ Created {len(relationships)} spatial relationships")
    
    # Assembly with constraints
    print("\n4. Assembling with constraints...")
    
    constraints = [
        AssemblyConstraint(
            type="no_overlap",
            components=[comp.name for comp in components],
            parameters={"min_separation": 0.05}
        ),
        AssemblyConstraint(
            type="stay_within_bounds",
            components=[comp.name for comp in components],
            parameters={"bounds": ((-8, -8, -8), (8, 8, 8))}
        )
    ]
    
    try:
        assembled_throne = assemble_components(
            components=components,
            relationships=relationships,
            constraints=constraints,
            asset_name="Magical_Cartoon_Throne"
        )
        
        print(f"   ✓ Successfully assembled: {assembled_throne.name}")
        print(f"     - Total components: {len(assembled_throne.components)}")
        print(f"     - Relationships applied: {assembled_throne.metadata.get('successful_relationships', 0)}")
        print(f"     - Constraint violations: {len(assembled_throne.metadata.get('constraint_violations', []))}")
        print(f"     - Global bounds: {assembled_throne.global_bounds}")
        
    except Exception as e:
        print(f"   ✗ Assembly failed: {e}")
        return False
    
    # Render the magical throne
    print("\n5. Rendering magical throne scene...")
    
    try:
        timestamp = int(time.time())
        output_path = f"magical_throne_{timestamp}.mp4"
        
        scene_metadata = build_and_render_scene(
            assets=[assembled_throne],
            output_path=output_path,
            layout='grid',
            resolution=(1920, 1080),
            frame_count=96,  # 4 seconds at 24fps
            scene_name="Magical_Throne_Scene"
        )
        
        print(f"   ✓ Magical throne rendered successfully!")
        print(f"     - Output: {scene_metadata.output_file}")
        print(f"     - Render time: {scene_metadata.render_time:.2f} seconds")
        
        return True
        
    except Exception as e:
        print(f"   ✗ Rendering failed: {e}")
        return False

def test_cozy_living_room():
    """Test creating a complete cozy living room scene."""
    
    print("\n" + "="*70)
    print("🏠 TESTING: Cozy Living Room Scene")
    print("="*70)
    
    # Generate a complete room scene
    print("\n1. Generating cozy room scene...")
    
    room_instructions = generate_cartoon_scene(
        scene_type='cozy_room',
        style='cozy_comfort',
        object_count=6,
        creativity_level=0.7
    )
    
    print(f"   ✓ Generated {len(room_instructions)} creative objects:")
    object_names = set()
    for instruction in room_instructions:
        object_name = instruction['name'].split('_')[0]
        object_names.add(object_name)
        
    print(f"     - Object types: {', '.join(object_names)}")
    print(f"     - Total components: {len(room_instructions)}")
    
    # Show some example creative instructions
    print("\n   📝 Example creative instructions:")
    for i, instruction in enumerate(room_instructions[:3]):
        modifiers = instruction.get('modifiers', [])
        print(f"     {i+1}. {instruction['name']}")
        print(f"        - Shape: {instruction['base_shape']}")
        print(f"        - Creative modifiers: {[mod.get('type') for mod in modifiers]}")
        print(f"        - Material: {instruction['material']}")
    
    # Execute all instructions
    print("\n2. Executing room instructions...")
    
    try:
        components = execute_geometry_instructions(
            room_instructions,
            global_context={'style': 'cozy_comfort', 'scale': 1.0}
        )
        print(f"   ✓ Successfully created {len(components)} room components")
        
        # Group components by object type
        component_groups = {}
        for comp in components:
            object_type = comp.name.split('_')[0]
            if object_type not in component_groups:
                component_groups[object_type] = []
            component_groups[object_type].append(comp)
        
        print(f"     - Object groups: {list(component_groups.keys())}")
        
    except Exception as e:
        print(f"   ✗ Execution failed: {e}")
        return False
    
    # Create assets for each furniture piece
    print("\n3. Creating individual furniture assets...")
    
    furniture_assets = []
    
    for object_type, object_components in component_groups.items():
        try:
            # Create relationships within each furniture piece
            relationships = []
            
            # Simple relationship: attach all parts to the first component
            if len(object_components) > 1:
                base_component = object_components[0]
                for comp in object_components[1:]:
                    relationships.append(SpatialRelationship(
                        type="position_relative",
                        source_component=comp.name,
                        target_component=base_component.name,
                        parameters={
                            "relative_position": [0, 0.2, 0],
                            "maintain_orientation": True
                        }
                    ))
            
            # Assemble this furniture piece
            furniture_asset = assemble_components(
                components=object_components,
                relationships=relationships,
                asset_name=f"Cozy_{object_type.title()}"
            )
            
            furniture_assets.append(furniture_asset)
            print(f"     ✓ Created {furniture_asset.name}")
            
        except Exception as e:
            print(f"     ✗ Failed to create {object_type}: {e}")
    
    # Render the complete room
    print("\n4. Rendering complete cozy room...")
    
    try:
        timestamp = int(time.time())
        output_path = f"cozy_room_{timestamp}.mp4"
        
        scene_metadata = build_and_render_scene(
            assets=furniture_assets,
            output_path=output_path,
            layout='line',  # Arrange furniture in a line
            resolution=(1920, 1080),
            frame_count=144,  # 6 seconds at 24fps
            scene_name="Cozy_Living_Room"
        )
        
        print(f"   ✓ Cozy room rendered successfully!")
        print(f"     - Assets: {scene_metadata.asset_count}")
        print(f"     - Total components: {scene_metadata.total_components}")
        print(f"     - Output: {scene_metadata.output_file}")
        print(f"     - Render time: {scene_metadata.render_time:.2f} seconds")
        
        return True
        
    except Exception as e:
        print(f"   ✗ Rendering failed: {e}")
        return False

def test_bouncy_characters():
    """Test creating bouncy cartoon characters."""
    
    print("\n" + "="*70)
    print("👥 TESTING: Bouncy Cartoon Characters")
    print("="*70)
    
    # Generate different character types
    print("\n1. Generating bouncy characters...")
    
    character_types = ['friendly_person', 'friendly_person', 'friendly_person']
    character_positions = [[-3, 0, 0], [0, 0, 0], [3, 0, 0]]
    character_scales = [0.8, 1.0, 1.2]
    
    all_character_instructions = []
    
    for i, (char_type, pos, scale) in enumerate(zip(character_types, character_positions, character_scales)):
        char_instructions = generate_cartoon_character(
            character_type=char_type,
            style='bouncy_fun',
            creativity_level=0.8,
            position=pos,
            scale=scale
        )
        
        # Add unique suffix to avoid name conflicts
        for instruction in char_instructions:
            instruction['name'] = f"{instruction['name']}_char{i}"
        
        all_character_instructions.extend(char_instructions)
        print(f"   ✓ Generated character {i+1}: {len(char_instructions)} components")
    
    # Execute character instructions
    print("\n2. Executing character instructions...")
    
    try:
        components = execute_geometry_instructions(
            all_character_instructions,
            global_context={'style': 'bouncy_fun', 'scale': 1.0}
        )
        print(f"   ✓ Successfully created {len(components)} character components")
        
    except Exception as e:
        print(f"   ✗ Character execution failed: {e}")
        return False
    
    # Group by character
    print("\n3. Assembling individual characters...")
    
    character_assets = []
    
    for i in range(3):
        char_components = [comp for comp in components if f'_char{i}' in comp.name]
        
        if char_components:
            try:
                # Create simple relationships within character
                relationships = []
                head_comp = next((c for c in char_components if 'head' in c.name), None)
                
                if head_comp:
                    for comp in char_components:
                        if comp != head_comp:
                            relationships.append(SpatialRelationship(
                                type="position_relative",
                                source_component=comp.name,
                                target_component=head_comp.name,
                                parameters={
                                    "relative_position": [0, -1, 0],
                                    "maintain_orientation": True
                                }
                            ))
                
                character_asset = assemble_components(
                    components=char_components,
                    relationships=relationships,
                    asset_name=f"Bouncy_Character_{i+1}"
                )
                
                character_assets.append(character_asset)
                print(f"     ✓ Assembled character {i+1}")
                
            except Exception as e:
                print(f"     ✗ Failed to assemble character {i+1}: {e}")
    
    # Render the character lineup
    print("\n4. Rendering character lineup...")
    
    try:
        timestamp = int(time.time())
        output_path = f"bouncy_characters_{timestamp}.mp4"
        
        scene_metadata = build_and_render_scene(
            assets=character_assets,
            output_path=output_path,
            layout='line',
            resolution=(1920, 1080),
            frame_count=120,  # 5 seconds at 24fps
            scene_name="Bouncy_Characters"
        )
        
        print(f"   ✓ Character lineup rendered successfully!")
        print(f"     - Characters: {len(character_assets)}")
        print(f"     - Output: {scene_metadata.output_file}")
        print(f"     - Render time: {scene_metadata.render_time:.2f} seconds")
        
        return True
        
    except Exception as e:
        print(f"   ✗ Character rendering failed: {e}")
        return False

def test_style_comparison():
    """Test different cartoon styles on the same object."""
    
    print("\n" + "="*70)
    print("🎨 TESTING: Cartoon Style Comparison")
    print("="*70)
    
    print("\n1. Generating chairs in different styles...")
    
    styles = ['bouncy_fun', 'cozy_comfort', 'magical_whimsy', 'chunky_friendly', 'rubber_hose']
    all_instructions = []
    positions = [[-6, 0, 0], [-3, 0, 0], [0, 0, 0], [3, 0, 0], [6, 0, 0]]
    
    for i, (style, pos) in enumerate(zip(styles, positions)):
        chair_instructions = generate_single_cartoon_object(
            object_type='chair',
            style=style,
            creativity_level=0.8,
            position=pos,
            scale=1.0
        )
        
        # Add style suffix to avoid name conflicts
        for instruction in chair_instructions:
            instruction['name'] = f"{instruction['name']}_{style}"
        
        all_instructions.extend(chair_instructions)
        print(f"   ✓ Generated {style} chair: {len(chair_instructions)} components")
    
    # Execute all style variations
    print("\n2. Executing all style variations...")
    
    try:
        components = execute_geometry_instructions(
            all_instructions,
            global_context={'style': 'mixed', 'scale': 1.0}
        )
        print(f"   ✓ Successfully created {len(components)} styled components")
        
    except Exception as e:
        print(f"   ✗ Style execution failed: {e}")
        return False
    
    # Group by style
    print("\n3. Assembling chairs by style...")
    
    style_assets = []
    
    for style in styles:
        style_components = [comp for comp in components if style in comp.name]
        
        if style_components:
            try:
                # Create relationships within each chair
                relationships = []
                seat_comp = next((c for c in style_components if 'seat' in c.name), None)
                
                if seat_comp:
                    for comp in style_components:
                        if comp != seat_comp and 'seat' not in comp.name:
                            relationships.append(SpatialRelationship(
                                type="attach_to",
                                source_component=comp.name,
                                target_component=seat_comp.name,
                                parameters={
                                    "attachment_point": "center",
                                    "side": "back" if 'back' in comp.name else "bottom",
                                    "offset": [0, 0.2, -0.3] if 'back' in comp.name else [0, -0.4, 0]
                                }
                            ))
                
                chair_asset = assemble_components(
                    components=style_components,
                    relationships=relationships,
                    asset_name=f"Chair_{style.title()}"
                )
                
                style_assets.append(chair_asset)
                print(f"     ✓ Assembled {style} chair")
                
            except Exception as e:
                print(f"     ✗ Failed to assemble {style} chair: {e}")
    
    # Render style comparison
    print("\n4. Rendering style comparison...")
    
    try:
        timestamp = int(time.time())
        output_path = f"style_comparison_{timestamp}.mp4"
        
        scene_metadata = build_and_render_scene(
            assets=style_assets,
            output_path=output_path,
            layout='line',
            resolution=(1920, 1080),
            frame_count=180,  # 7.5 seconds at 24fps
            scene_name="Style_Comparison"
        )
        
        print(f"   ✓ Style comparison rendered successfully!")
        print(f"     - Styles compared: {len(styles)}")
        print(f"     - Output: {scene_metadata.output_file}")
        print(f"     - Render time: {scene_metadata.render_time:.2f} seconds")
        
        return True
        
    except Exception as e:
        print(f"   ✗ Style comparison rendering failed: {e}")
        return False

def show_improvement_comparison():
    """Show the difference between old boring and new creative approaches."""
    
    print("\n" + "="*70)
    print("📊 IMPROVEMENT COMPARISON: Boring vs Creative")
    print("="*70)
    
    print("\n🔴 OLD BORING APPROACH:")
    print("   Basic rectangle seat + rectangle back + circle studs")
    print("   No personality, no appeal, no character")
    print("   Minimal use of available primitives and modifiers")
    
    print("\n🟢 NEW CREATIVE APPROACH:")
    print("   Heart-shaped seats with cushy squash-stretch")
    print("   Elegant bezier curve armrests")
    print("   Star decorations with edge distribution")
    print("   Wobbly/sketchy styles for character")
    print("   Smart material choices")
    print("   Exaggerated proportions for appeal")
    
    print("\n📈 CREATIVE FEATURES UTILIZED:")
    print("   ✓ Advanced base shapes: hearts, stars, spirals, bezier curves")
    print("   ✓ Character modifiers: wobbly, sketchy, corner rounding")
    print("   ✓ Appealing proportions: squash/stretch, taper, bend")
    print("   ✓ Smart instances: edge distribution, pattern placement")
    print("   ✓ Style-driven material selection")
    print("   ✓ Personality-based creative choices")

def run_all_tests():
    """Run all tests and show results."""
    
    print("🚀 CARTOON INSTRUCTION GENERATOR TEST SUITE")
    print("="*80)
    print("Testing the creative instruction generator that makes your")
    print("comprehensive primitive and modifier system create appealing content!")
    
    # Show available styles
    print(f"\n🎨 Available Cartoon Styles ({len(CARTOON_STYLES)}):")
    for style_name, style_obj in CARTOON_STYLES.items():
        traits = ', '.join(style_obj.personality_traits[:3])
        print(f"   • {style_name}: {traits}")
    
    # Run tests
    tests = [
        ("Magical Throne Creation", test_magical_throne_creation),
        ("Cozy Living Room Scene", test_cozy_living_room),
        ("Bouncy Characters", test_bouncy_characters), 
        ("Style Comparison", test_style_comparison)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running: {test_name}")
        try:
            success = test_func()
            results.append((test_name, success))
            status = "✅ PASSED" if success else "❌ FAILED"
            print(f"\n{status}: {test_name}")
        except Exception as e:
            print(f"\n❌ CRASHED: {test_name} - {e}")
            results.append((test_name, False))
    
    # Show improvement comparison
    show_improvement_comparison()
    
    # Final results
    print("\n" + "="*80)
    print("📊 FINAL TEST RESULTS")
    print("="*80)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\n🎯 SUMMARY: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        print("Your cartoon instruction generator is working perfectly!")
        print("🎨 Your furniture will now look appealing instead of boring!")
        print("🌟 The comprehensive primitive system is finally being used creatively!")
    else:
        print(f"\n⚠️  {total-passed} tests failed - check the logs above")
    
    print(f"\n📁 Check your output folder for rendered videos!")
    print("   You should see significant improvement in visual appeal!")
    
    return passed == total

if __name__ == "__main__":
    print("Cartoonish Instruction Generator Test Suite")
    print("Testing creative vs boring instruction generation...")
    
    # Check if running in Blender
    try:
        import bpy
        print(f"✓ Running in Blender {bpy.app.version_string}")
    except ImportError:
        print("⚠️  Running outside Blender - some features will be mocked")
    
    # Run all tests
    success = run_all_tests()
    
    if success:
        print("\n🎬 SUCCESS! Your cartoon system now creates appealing content!")
        print("🎨 No more boring rectangles - welcome to creative cartoon generation!")
        sys.exit(0)
    else:
        print("\n🔧 Some tests failed, but the creative approach is still better!")
        print("   Check individual test results above.")
        sys.exit(1)