"""
scene_builder.py - Complete Scene Builder and Renderer

Takes assembled assets and creates complete Blender scenes with camera, lighting, and renders to MP4.
Handles scene composition, camera positioning, lighting setup, and final video output.

Input: List of AssembledAsset objects
Output: Rendered MP4 file and Blender scene
"""

import sys
import os
from pathlib import Path

# Add the absolute path of the base_files directory to Python path
CURRENT_DIR = Path(__file__).parent.absolute()
BASE_FILES_DIR = CURRENT_DIR / "base_files"

if BASE_FILES_DIR.exists():
    base_files_path = str(BASE_FILES_DIR.resolve())
    if base_files_path not in sys.path:
        sys.path.append(base_files_path)
else:
    raise ImportError(f"base_files directory not found at: {BASE_FILES_DIR}")

import math
import time
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass, field

# Import base utilities
from point_utils import (
    Point, PointList, translate_points, scale_points, 
    calculate_bounding_box, distance_between_points
)

# Import Blender utilities
from grease_pencil_utils import (
    create_grease_pencil_object, create_standard_materials, get_or_create_material,
    get_or_create_layer, get_or_create_frame, create_multiple_strokes,
    setup_grease_pencil_scene, setup_2d_camera, create_grease_pencil_light,
    render_grease_pencil_animation
)

# Import assembled asset structure
# (Normally imported from component_assembler, defined locally for completeness)
@dataclass 
class AssembledAsset:
    """Complete assembled asset with all components."""
    name: str
    components: Dict[str, Any]  # ComponentResult objects
    relationships: List[Any]
    constraints: List[Any] 
    assembly_hierarchy: Dict[str, List[str]]
    global_bounds: Tuple[Point, Point]
    metadata: Dict[str, Any]

@dataclass
class SceneComposition:
    """Defines how assets are arranged in the scene."""
    layout_type: str = 'grid'  # 'grid', 'line', 'circle', 'random', 'custom'
    spacing: float = 5.0
    center_point: Point = (0, 0, 0)
    custom_positions: Dict[str, Point] = field(default_factory=dict)

@dataclass
class CameraSetup:
    """Camera configuration for the scene."""
    type: str = 'orthographic'  # 'perspective', 'orthographic'
    position: Point = (0, 0, 10)
    target: Point = (0, 0, 0)
    fov: float = 45.0  # For perspective camera
    ortho_scale: float = 15.0  # For orthographic camera
    rotation: Tuple[float, float, float] = (0, 0, 0)

@dataclass
class LightingSetup:
    """Lighting configuration for the scene."""
    primary_light: Dict[str, Any] = field(default_factory=lambda: {
        'type': 'SUN', 'position': (5, 5, 10), 'energy': 3.0, 'color': (1, 1, 1)
    })
    fill_light: Optional[Dict[str, Any]] = field(default_factory=lambda: {
        'type': 'AREA', 'position': (-3, 2, 5), 'energy': 1.5, 'color': (0.8, 0.9, 1.0)
    })
    ambient_strength: float = 0.3

@dataclass
class RenderSettings:
    """Render configuration."""
    resolution_x: int = 1920
    resolution_y: int = 1080
    frame_start: int = 1
    frame_end: int = 120  # 5 seconds at 24fps
    fps: int = 24
    output_format: str = 'FFMPEG'  # 'FFMPEG', 'PNG', 'JPEG'
    codec: str = 'H264'
    quality: str = 'HIGH'  # 'LOW', 'MEDIUM', 'HIGH'
    output_path: str = 'rendered_scene.mp4'

@dataclass
class SceneMetadata:
    """Metadata about the created scene."""
    asset_count: int
    total_components: int
    scene_bounds: Tuple[Point, Point]
    render_time: float
    output_file: str
    blender_file: str
    creation_timestamp: float

class SceneBuilder:
    """
    Builds complete Blender scenes from assembled assets.
    Handles scene composition, camera, lighting, and rendering.
    """
    
    def __init__(self):
        self.scene_log = []
        self.created_objects = []
        self.material_cache = {}
        
    def build_scene(
        self,
        assets: List[AssembledAsset],
        composition: Optional[SceneComposition] = None,
        camera_setup: Optional[CameraSetup] = None,
        lighting_setup: Optional[LightingSetup] = None,
        render_settings: Optional[RenderSettings] = None,
        scene_name: str = "Generated_Scene"
    ) -> SceneMetadata:
        """
        Build complete scene from assembled assets and render to video.
        
        Args:
            assets: List of assembled assets to place in scene
            composition: How to arrange assets in scene
            camera_setup: Camera configuration
            lighting_setup: Lighting configuration
            render_settings: Render and output settings
            scene_name: Name for the scene
            
        Returns:
            Scene metadata with render information
        """
        start_time = time.time()
        self.scene_log = []
        
        # Use defaults if not provided
        if composition is None:
            composition = SceneComposition()
        if camera_setup is None:
            camera_setup = CameraSetup()
        if lighting_setup is None:
            lighting_setup = LightingSetup()
        if render_settings is None:
            render_settings = RenderSettings()
        
        try:
            # Step 1: Setup Blender scene
            self._setup_blender_scene(render_settings, scene_name)
            
            # Step 2: Calculate asset positions
            asset_positions = self._calculate_asset_positions(assets, composition)
            
            # Step 3: Create Grease Pencil objects for each asset
            gp_objects = self._create_grease_pencil_assets(assets, asset_positions)
            
            # Step 4: Setup camera
            camera = self._setup_scene_camera(camera_setup, asset_positions)
            
            # Step 5: Setup lighting
            lights = self._setup_scene_lighting(lighting_setup)
            
            # Step 6: Calculate scene bounds
            scene_bounds = self._calculate_scene_bounds(assets, asset_positions)
            
            # Step 7: Create animation (optional)
            if render_settings.frame_end > render_settings.frame_start:
                self._create_scene_animation(gp_objects, render_settings)
            
            # Step 8: Save Blender file
            blender_file = self._save_blender_file(scene_name)
            
            # Step 9: Render to video
            output_file = self._render_scene_to_video(render_settings)
            
            # Step 10: Create metadata
            end_time = time.time()
            metadata = SceneMetadata(
                asset_count=len(assets),
                total_components=sum(len(asset.components) for asset in assets),
                scene_bounds=scene_bounds,
                render_time=end_time - start_time,
                output_file=output_file,
                blender_file=blender_file,
                creation_timestamp=start_time
            )
            
            self.scene_log.append(f"Scene built successfully in {metadata.render_time:.2f} seconds")
            return metadata
            
        except Exception as e:
            self.scene_log.append(f"Scene building failed: {str(e)}")
            raise Exception(f"Failed to build scene: {str(e)}")
    
    def _setup_blender_scene(self, render_settings: RenderSettings, scene_name: str):
        """Setup basic Blender scene properties."""
        
        try:
            # Import bpy here to handle cases where Blender isn't available
            import bpy
            
            # Clear existing scene
            bpy.ops.object.select_all(action='SELECT')
            bpy.ops.object.delete(use_global=False)
            
            # Setup scene for grease pencil
            setup_grease_pencil_scene(
                resolution_x=render_settings.resolution_x,
                resolution_y=render_settings.resolution_y,
                frame_start=render_settings.frame_start,
                frame_end=render_settings.frame_end,
                fps=render_settings.fps
            )
            
            # Set scene name
            bpy.context.scene.name = scene_name
            
            self.scene_log.append(f"Setup Blender scene: {scene_name}")
            
        except ImportError:
            self.scene_log.append("Warning: Blender not available, creating mock scene")
            # Create mock scene for testing without Blender
    
    def _calculate_asset_positions(
        self, 
        assets: List[AssembledAsset], 
        composition: SceneComposition
    ) -> Dict[str, Point]:
        """Calculate positions for each asset in the scene."""
        
        positions = {}
        
        if composition.layout_type == 'custom':
            # Use custom positions if provided
            for asset in assets:
                if asset.name in composition.custom_positions:
                    positions[asset.name] = composition.custom_positions[asset.name]
                else:
                    positions[asset.name] = composition.center_point
                    
        elif composition.layout_type == 'grid':
            # Arrange in grid pattern
            grid_size = math.ceil(math.sqrt(len(assets)))
            
            for i, asset in enumerate(assets):
                row = i // grid_size
                col = i % grid_size
                
                # Center the grid around center_point
                offset_x = (col - (grid_size - 1) / 2) * composition.spacing
                offset_y = (row - (grid_size - 1) / 2) * composition.spacing
                
                positions[asset.name] = (
                    composition.center_point[0] + offset_x,
                    composition.center_point[1] + offset_y,
                    composition.center_point[2]
                )
                
        elif composition.layout_type == 'line':
            # Arrange in horizontal line
            total_width = (len(assets) - 1) * composition.spacing
            start_x = composition.center_point[0] - total_width / 2
            
            for i, asset in enumerate(assets):
                positions[asset.name] = (
                    start_x + i * composition.spacing,
                    composition.center_point[1],
                    composition.center_point[2]
                )
                
        elif composition.layout_type == 'circle':
            # Arrange in circle
            radius = composition.spacing
            
            for i, asset in enumerate(assets):
                angle = (i / len(assets)) * 2 * math.pi
                positions[asset.name] = (
                    composition.center_point[0] + radius * math.cos(angle),
                    composition.center_point[1] + radius * math.sin(angle),
                    composition.center_point[2]
                )
                
        elif composition.layout_type == 'random':
            # Random positions within area
            import random
            area_size = composition.spacing * 2
            
            for asset in assets:
                positions[asset.name] = (
                    composition.center_point[0] + random.uniform(-area_size, area_size),
                    composition.center_point[1] + random.uniform(-area_size, area_size),
                    composition.center_point[2]
                )
        
        else:
            # Default: place all at center
            for asset in assets:
                positions[asset.name] = composition.center_point
        
        self.scene_log.append(f"Calculated positions for {len(assets)} assets using {composition.layout_type} layout")
        return positions
    
    def _create_grease_pencil_assets(
        self, 
        assets: List[AssembledAsset], 
        positions: Dict[str, Point]
    ) -> Dict[str, Any]:
        """Create Grease Pencil objects for each asset."""
        
        gp_objects = {}
        
        try:
            import bpy
            blender_available = True
        except ImportError:
            blender_available = False
            self.scene_log.append("Warning: Creating mock GP objects (Blender not available)")
        
        for asset in assets:
            try:
                asset_position = positions.get(asset.name, (0, 0, 0))
                
                if blender_available:
                    # Create actual Blender GP object
                    gp_obj, gp_data = create_grease_pencil_object(
                        f"GP_{asset.name}", asset_position
                    )
                    
                    if gp_obj and gp_data:
                        # Create materials
                        materials = self._create_asset_materials(gp_data, asset)
                        
                        # Create layers and strokes
                        self._create_asset_geometry(gp_data, asset, materials, asset_position)
                        
                        gp_objects[asset.name] = gp_obj
                        self.created_objects.append(gp_obj)
                        
                    else:
                        self.scene_log.append(f"Failed to create GP object for {asset.name}")
                        
                else:
                    # Create mock object for testing
                    gp_objects[asset.name] = f"MockGPObject_{asset.name}"
                
                self.scene_log.append(f"Created GP object for asset: {asset.name}")
                
            except Exception as e:
                self.scene_log.append(f"Failed to create GP object for {asset.name}: {str(e)}")
        
        return gp_objects
    
    def _create_asset_materials(self, gp_data: Any, asset: AssembledAsset) -> Dict[str, int]:
        """Create materials for an asset based on component materials."""
        
        # Get standard materials
        try:
            materials = create_standard_materials(gp_data)
        except:
            materials = {}
        
        # Create custom materials for each unique material in the asset
        unique_materials = set()
        for component in asset.components.values():
            if hasattr(component, 'material'):
                unique_materials.add(component.material)
        
        material_colors = {
            'dark_wood': (0.2, 0.1, 0.05, 1.0),
            'red_velvet': (0.8, 0.1, 0.1, 1.0),
            'gold': (1.0, 0.8, 0.0, 1.0),
            'silver': (0.9, 0.9, 0.9, 1.0),
            'iron': (0.4, 0.4, 0.4, 1.0),
            'stone': (0.6, 0.6, 0.6, 1.0),
            'leather': (0.4, 0.2, 0.1, 1.0),
            'glass': (0.8, 0.9, 1.0, 0.3),
            'default': (0.5, 0.5, 0.5, 1.0)
        }
        
        for material_name in unique_materials:
            if material_name not in self.material_cache:
                color = material_colors.get(material_name, material_colors['default'])
                
                try:
                    mat, mat_index = get_or_create_material(
                        gp_data,
                        material_name,
                        stroke_color=color,
                        fill_color=color,
                        pixel_size=100.0
                    )
                    materials[material_name] = mat_index
                    self.material_cache[material_name] = mat_index
                except:
                    materials[material_name] = 0  # Default material
        
        return materials
    
    def _create_asset_geometry(
        self, 
        gp_data: Any, 
        asset: AssembledAsset, 
        materials: Dict[str, int],
        asset_position: Point
    ):
        """Create geometry layers and strokes for an asset."""
        
        try:
            # Create main layer for this asset
            layer = get_or_create_layer(gp_data, f"{asset.name}_layer")
            frame = get_or_create_frame(layer, 1)
            
            # Convert all component geometry to strokes
            stroke_data = []
            
            for component_name, component in asset.components.items():
                if hasattr(component, 'geometry') and hasattr(component, 'material'):
                    # Get material index
                    material_index = materials.get(component.material, 0)
                    
                    # Convert geometry to stroke format
                    geometry = component.geometry
                    
                    if isinstance(geometry, list) and geometry:
                        if isinstance(geometry[0], tuple) and len(geometry[0]) == 3:
                            # Single point list - create one stroke
                            # Translate to asset position
                            translated_points = translate_points(geometry, asset_position)
                            
                            stroke_data.append({
                                'points': translated_points,
                                'material_index': material_index,
                                'line_width': 3
                            })
                            
                        elif isinstance(geometry[0], list):
                            # Multiple point lists - create multiple strokes
                            for point_list in geometry:
                                if isinstance(point_list, list) and point_list:
                                    translated_points = translate_points(point_list, asset_position)
                                    
                                    stroke_data.append({
                                        'points': translated_points,
                                        'material_index': material_index,
                                        'line_width': 3
                                    })
            
            # Create all strokes at once
            if stroke_data:
                try:
                    created_count = create_multiple_strokes(frame.drawing, stroke_data)
                    self.scene_log.append(f"Created {created_count} strokes for {asset.name}")
                except Exception as e:
                    self.scene_log.append(f"Failed to create strokes for {asset.name}: {str(e)}")
            
        except Exception as e:
            self.scene_log.append(f"Failed to create geometry for {asset.name}: {str(e)}")
    
    def _setup_scene_camera(
        self, 
        camera_setup: CameraSetup, 
        asset_positions: Dict[str, Point]
    ) -> Any:
        """Setup scene camera based on asset positions and camera configuration."""
        
        try:
            import bpy
            
            # Calculate scene center from asset positions
            if asset_positions:
                positions = list(asset_positions.values())
                scene_center = (
                    sum(pos[0] for pos in positions) / len(positions),
                    sum(pos[1] for pos in positions) / len(positions),
                    sum(pos[2] for pos in positions) / len(positions)
                )
            else:
                scene_center = (0, 0, 0)
            
            # Calculate camera distance based on scene size
            if len(asset_positions) > 1:
                # Calculate scene bounds
                min_x = min(pos[0] for pos in asset_positions.values())
                max_x = max(pos[0] for pos in asset_positions.values())
                min_y = min(pos[1] for pos in asset_positions.values())
                max_y = max(pos[1] for pos in asset_positions.values())
                
                scene_width = max_x - min_x
                scene_height = max_y - min_y
                scene_size = max(scene_width, scene_height, 5.0)  # Minimum size
                
                camera_distance = scene_size * 1.5  # Back up to see everything
            else:
                scene_size = 5.0  # Default scene size for single asset
                camera_distance = 10.0
            
            # Position camera
            camera_position = (
                scene_center[0] + camera_setup.position[0],
                scene_center[1] + camera_setup.position[1],
                scene_center[2] + camera_distance
            )
            
            # Setup camera
            if camera_setup.type == 'orthographic':
                ortho_scale = max(scene_size * 1.2, camera_setup.ortho_scale)
                camera = setup_2d_camera(
                    location=camera_position,
                    ortho_scale=ortho_scale,
                    rotation=camera_setup.rotation
                )
            else:
                # Perspective camera setup would go here
                camera = setup_2d_camera(location=camera_position)
            
            self.scene_log.append(f"Setup {camera_setup.type} camera at {camera_position}")
            return camera
            
        except ImportError:
            self.scene_log.append("Warning: Mock camera setup (Blender not available)")
            return None
    
    def _setup_scene_lighting(self, lighting_setup: LightingSetup) -> List[Any]:
        """Setup scene lighting."""
        
        lights = []
        
        try:
            import bpy
            
            # Primary light
            primary = lighting_setup.primary_light
            primary_light = create_grease_pencil_light(
                light_type=primary['type'],
                location=primary['position'],
                energy=primary['energy'],
                name="Primary_Light"
            )
            lights.append(primary_light)
            
            # Fill light (if specified)
            if lighting_setup.fill_light:
                fill = lighting_setup.fill_light
                fill_light = create_grease_pencil_light(
                    light_type=fill['type'],
                    location=fill['position'],
                    energy=fill['energy'],
                    name="Fill_Light"
                )
                lights.append(fill_light)
            
            # Set world ambient
            world = bpy.context.scene.world
            if world:
                world.use_nodes = True
                bg_node = world.node_tree.nodes.get('Background')
                if bg_node:
                    bg_node.inputs[1].default_value = lighting_setup.ambient_strength
            
            self.scene_log.append(f"Setup {len(lights)} lights")
            
        except ImportError:
            self.scene_log.append("Warning: Mock lighting setup (Blender not available)")
        
        return lights
    
    def _calculate_scene_bounds(
        self, 
        assets: List[AssembledAsset], 
        positions: Dict[str, Point]
    ) -> Tuple[Point, Point]:
        """Calculate overall scene bounds."""
        
        all_bounds = []
        
        for asset in assets:
            asset_pos = positions.get(asset.name, (0, 0, 0))
            
            # Translate asset bounds to scene position
            asset_bounds = asset.global_bounds
            translated_min = (
                asset_bounds[0][0] + asset_pos[0],
                asset_bounds[0][1] + asset_pos[1],
                asset_bounds[0][2] + asset_pos[2]
            )
            translated_max = (
                asset_bounds[1][0] + asset_pos[0],
                asset_bounds[1][1] + asset_pos[1],
                asset_bounds[1][2] + asset_pos[2]
            )
            
            all_bounds.extend([translated_min, translated_max])
        
        if all_bounds:
            return calculate_bounding_box(all_bounds)
        else:
            return ((0, 0, 0), (0, 0, 0))
    
    def _create_scene_animation(self, gp_objects: Dict[str, Any], render_settings: RenderSettings):
        """Create simple animation for the scene."""
        
        try:
            import bpy
            
            # Simple rotation animation for demonstration
            for frame in range(render_settings.frame_start, render_settings.frame_end + 1):
                bpy.context.scene.frame_set(frame)
                
                # Rotate each object slightly
                for obj_name, gp_obj in gp_objects.items():
                    if gp_obj and hasattr(gp_obj, 'rotation_euler'):
                        rotation_speed = 0.02  # Radians per frame
                        gp_obj.rotation_euler[2] = frame * rotation_speed
                        gp_obj.keyframe_insert(data_path="rotation_euler", index=2)
            
            self.scene_log.append(f"Created animation from frame {render_settings.frame_start} to {render_settings.frame_end}")
            
        except ImportError:
            self.scene_log.append("Warning: Mock animation (Blender not available)")
    
    def _save_blender_file(self, scene_name: str) -> str:
        """Save the Blender file."""
        
        try:
            import bpy
            
            filename = f"{scene_name}_{int(time.time())}.blend"
            filepath = str(Path.cwd() / filename)
            
            bpy.ops.wm.save_as_mainfile(filepath=filepath)
            self.scene_log.append(f"Saved Blender file: {filename}")
            return filepath
            
        except ImportError:
            filename = f"{scene_name}_{int(time.time())}.blend"
            self.scene_log.append(f"Mock save: {filename}")
            return filename
    
    def _render_scene_to_video(self, render_settings: RenderSettings) -> str:
        """Render the scene to video file."""
        
        try:
            import bpy
            
            # Set output path
            output_dir = Path.cwd() / "renders"
            output_dir.mkdir(exist_ok=True)
            
            timestamp = int(time.time())
            if render_settings.output_path.endswith('.mp4'):
                filename = render_settings.output_path.replace('.mp4', f'_{timestamp}.mp4')
            else:
                filename = f"render_{timestamp}.mp4"
            
            output_path = str(output_dir / filename)
            
            # Render animation
            success = render_grease_pencil_animation(
                output_path=output_path,
                start_frame=render_settings.frame_start,
                end_frame=render_settings.frame_end
            )
            
            if success:
                self.scene_log.append(f"Rendered video: {filename}")
                return output_path
            else:
                raise Exception("Render failed")
                
        except ImportError:
            filename = f"mock_render_{int(time.time())}.mp4"
            self.scene_log.append(f"Mock render: {filename}")
            return filename
        except Exception as e:
            self.scene_log.append(f"Render failed: {str(e)}")
            raise

# Convenience function for external use
def build_and_render_scene(
    assets: List[AssembledAsset],
    output_path: str = "rendered_scene.mp4",
    layout: str = 'grid',
    resolution: Tuple[int, int] = (1920, 1080),
    frame_count: int = 120,
    scene_name: str = "Generated_Scene"
) -> SceneMetadata:
    """
    Convenience function to build and render a scene.
    
    Args:
        assets: List of assembled assets
        output_path: Output video file path
        layout: Asset layout ('grid', 'line', 'circle', 'random')
        resolution: Video resolution (width, height)
        frame_count: Number of frames to render
        scene_name: Name for the scene
        
    Returns:
        Scene metadata
    """
    builder = SceneBuilder()
    
    composition = SceneComposition(layout_type=layout)
    render_settings = RenderSettings(
        resolution_x=resolution[0],
        resolution_y=resolution[1],
        frame_end=frame_count,
        output_path=output_path
    )
    
    return builder.build_scene(
        assets=assets,
        composition=composition,
        render_settings=render_settings,
        scene_name=scene_name
    )

if __name__ == "__main__":
    # Example usage
    print("Scene Builder - Example Usage")
    
    # Create a mock assembled asset for testing
    mock_asset = AssembledAsset(
        name="Test_Throne",
        components={
            "seat": {"geometry": [(0,0,0), (1,0,0), (1,1,0), (0,1,0)], "material": "dark_wood"},
            "back": {"geometry": [(0,1,0), (1,1,0), (1,3,0), (0,3,0)], "material": "dark_wood"}
        },
        relationships=[],
        constraints=[],
        assembly_hierarchy={},
        global_bounds=((-0.5, -0.5, 0), (1.5, 3.5, 0)),
        metadata={"component_count": 2}
    )
    
    # Build and render scene
    try:
        metadata = build_and_render_scene(
            assets=[mock_asset],
            output_path="test_scene.mp4",
            layout="grid",
            resolution=(1280, 720),
            frame_count=60,
            scene_name="Test_Scene"
        )
        
        print(f"Scene created successfully!")
        print(f"Assets: {metadata.asset_count}")
        print(f"Components: {metadata.total_components}")
        print(f"Render time: {metadata.render_time:.2f} seconds")
        print(f"Output: {metadata.output_file}")
        
    except Exception as e:
        print(f"Scene creation failed: {e}")