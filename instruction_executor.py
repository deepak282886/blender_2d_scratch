"""
instruction_executor.py - Geometry Instruction Executor

Takes geometry instructions from LLM and executes them using base shape functions.
Pure deterministic execution - no LLM calls, just mathematical operations.

Input: Structured geometry instructions
Output: Positioned components ready for assembly
"""

import sys
import os
from pathlib import Path

# Add the absolute path of the base_files directory to Python path
# All 7 base files are located in the base_files folder
CURRENT_DIR = Path(__file__).parent.absolute()
BASE_FILES_DIR = CURRENT_DIR / "base_files"

# Add base_files directory to Python path for imports
if BASE_FILES_DIR.exists():
    base_files_path = str(BASE_FILES_DIR.resolve())
    if base_files_path not in sys.path:
        sys.path.append(base_files_path)
else:
    raise ImportError(f"base_files directory not found at: {BASE_FILES_DIR}")

print(f"Added to Python path: {BASE_FILES_DIR}")

import math
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass, field

# Import all base libraries
from point_utils import (
    Point, PointList, create_point, translate_points, scale_points, 
    rotate_points_2d, interpolate_points, calculate_bounding_box
)
from base_shapes import (
    create_circle, create_ellipse, create_rectangle, create_triangle_isosceles,
    create_line, create_arc, create_bezier_curve, create_star, create_heart,
    create_trapezoid, create_spiral
)
from shape_modifiers import (
    apply_squash_stretch, apply_taper, apply_bend, apply_twist,
    apply_corner_rounding, apply_edge_variation, apply_sketchy_style,
    apply_wobbly_style, apply_clean_vector_style, apply_geometric_style
)
from head_shapes import (
    create_head_circle, create_head_oval_vertical, create_head_square,
    create_head_heart, create_head_egg
)
from facial_features import (
    create_eye_basic_circle, create_eye_oval, create_mouth_line,
    create_mouth_smile, create_nose_dot, create_eyebrow_line
)
from body_parts import (
    create_torso_cylinder, create_torso_oval, create_limb_tube,
    create_hand_circle, create_foot_oval
)

# Type definitions
GeometryInstruction = Dict[str, Any]

@dataclass
class ComponentResult:
    """Result from executing a geometry instruction."""
    name: str
    geometry: Any
    material: str
    position: List[float]
    dimensions: Dict[str, Any]
    instances: int
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ExecutionContext:
    """Context for tracking execution state and shared data."""
    global_style: str = 'cartoon'
    global_scale: float = 1.0
    material_overrides: Dict[str, Any] = field(default_factory=dict)
    error_log: List[str] = field(default_factory=list)

class InstructionExecutor:
    """
    Executes geometry instructions using base shape libraries.
    Handles shape creation, modifier application, and positioning.
    """
    
    def __init__(self):
        self.context = ExecutionContext()
        self._shape_factory_map = self._build_shape_factory_map()
        self._modifier_factory_map = self._build_modifier_factory_map()
    
    def execute_instructions(
        self, 
        instructions: List[GeometryInstruction],
        global_context: Optional[Dict[str, Any]] = None
    ) -> List[ComponentResult]:
        """
        Execute a list of geometry instructions.
        
        Args:
            instructions: List of instruction dictionaries
            global_context: Optional global settings (style, scale, etc.)
            
        Returns:
            List of component results with geometry and metadata
        """
        # Update context with global settings
        if global_context:
            self._update_context(global_context)
        
        results = []
        
        for i, instruction in enumerate(instructions):
            result = self._execute_single_instruction(instruction, i)
            results.append(result)
        
        return results
    
    def _execute_single_instruction(
        self, 
        instruction: GeometryInstruction, 
        instruction_id: int
    ) -> ComponentResult:
        """Execute a single geometry instruction."""
        
        # Extract instruction components
        component_name = instruction.get('name', f'component_{instruction_id}')
        base_shape = instruction.get('base_shape', 'rectangle')
        dimensions = instruction.get('dimensions', {})
        modifiers = instruction.get('modifiers', [])
        material = instruction.get('material', 'default')
        position = instruction.get('position', [0, 0, 0])
        instances = instruction.get('instances', 1)
        
        # Step 1: Create base shape
        base_geometry = self._create_base_shape(base_shape, dimensions)
        
        # Step 2: Apply modifiers in sequence
        modified_geometry = base_geometry
        for modifier in modifiers:
            modified_geometry = self._apply_modifier(modified_geometry, modifier)
        
        # Step 3: Position the component
        positioned_geometry = self._position_component(modified_geometry, position)
        
        # Step 4: Handle multiple instances
        final_geometry = positioned_geometry
        if instances > 1:
            final_geometry = self._create_instances(positioned_geometry, instances, instruction)
        
        # Step 5: Create result structure
        result = ComponentResult(
            name=component_name,
            geometry=final_geometry,
            material=material,
            position=position,
            dimensions=dimensions,
            instances=instances,
            metadata={
                'base_shape': base_shape,
                'modifiers_applied': [mod.get('type', str(mod)) for mod in modifiers],
                'instruction_id': instruction_id,
                'bounds': self._calculate_bounds(final_geometry)
            }
        )
        
        return result
    
    def _create_base_shape(self, shape_type: str, dimensions: Dict[str, Any]) -> PointList:
        """Create base shape using appropriate factory function."""
        
        if shape_type not in self._shape_factory_map:
            raise ValueError(f"Unknown shape type: {shape_type}")
        
        factory_func = self._shape_factory_map[shape_type]
        
        # Extract common parameters
        center = dimensions.get('center', (0, 0, 0))
        
        # Call appropriate factory with dimensions
        geometry = factory_func(dimensions, center)
        
        if not geometry or len(geometry) == 0:
            raise ValueError(f"Factory produced empty geometry for {shape_type}")
        
        return geometry
    
    def _apply_modifier(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        """Apply a single modifier to geometry."""
        
        modifier_type = modifier.get('type', modifier.get('name', 'unknown'))
        
        if modifier_type not in self._modifier_factory_map:
            raise ValueError(f"Unknown modifier type: {modifier_type}")
        
        modifier_func = self._modifier_factory_map[modifier_type]
        
        modified_geometry = modifier_func(geometry, modifier)
        return modified_geometry if modified_geometry else geometry
    
    def _position_component(self, geometry: PointList, position: List[float]) -> PointList:
        """Position component at specified location."""
        
        if len(position) != 3:
            raise ValueError(f"Position must have 3 coordinates, got {len(position)}")
        
        offset = (position[0], position[1], position[2])
        return translate_points(geometry, offset)
    
    def _create_instances(
        self, 
        base_geometry: PointList, 
        count: int, 
        instruction: GeometryInstruction
    ) -> List[PointList]:
        """Create multiple instances of a component."""
        
        pattern = instruction.get('pattern', 'linear')
        spacing = instruction.get('spacing', 1.0)
        
        instances = []
        
        if pattern == 'linear':
            # Linear arrangement along X axis
            for i in range(count):
                offset = (i * spacing, 0, 0)
                instance = translate_points(base_geometry, offset)
                instances.append(instance)
                
        elif pattern == 'circular':
            # Circular arrangement
            radius = instruction.get('radius', 2.0)
            for i in range(count):
                angle = (i / count) * 2 * math.pi
                offset = (radius * math.cos(angle), radius * math.sin(angle), 0)
                instance = translate_points(base_geometry, offset)
                instances.append(instance)
                
        elif pattern == 'edge_distribution':
            # Distribute along edges (for studs, decorations, etc.)
            # Simplified - would need the parent component bounds
            for i in range(count):
                # Placeholder distribution
                offset = (i * spacing * 0.5, 0, 0)
                instance = translate_points(base_geometry, offset)
                instances.append(instance)
                
        else:
            # Default to single instance
            instances = [base_geometry]
        
        return instances
    
    def _calculate_bounds(self, geometry: Union[PointList, List[PointList]]) -> Tuple[Point, Point]:
        """Calculate bounding box of geometry."""
        
        all_points = []
        
        if isinstance(geometry, list) and geometry:
            if isinstance(geometry[0], (tuple, list)) and len(geometry[0]) == 3:
                # Single point list
                all_points = geometry
            else:
                # List of point lists
                for point_list in geometry:
                    if isinstance(point_list, list):
                        all_points.extend(point_list)
        
        if not all_points:
            return ((0, 0, 0), (0, 0, 0))
        
        return calculate_bounding_box(all_points)
    
    def _update_context(self, global_context: Dict[str, Any]):
        """Update execution context with global settings."""
        
        if 'style' in global_context:
            self.context.global_style = global_context['style']
        if 'scale' in global_context:
            self.context.global_scale = global_context['scale']
        if 'materials' in global_context:
            self.context.material_overrides.update(global_context['materials'])
    
    def _build_shape_factory_map(self) -> Dict[str, callable]:
        """Build mapping of shape names to factory functions."""
        
        return {
            # Basic shapes
            'circle': self._create_circle,
            'ellipse': self._create_ellipse,
            'rectangle': self._create_rectangle,
            'square': self._create_square,
            'triangle': self._create_triangle,
            'line': self._create_line,
            'arc': self._create_arc,
            'bezier_curve': self._create_bezier_curve,
            'star': self._create_star,
            'heart': self._create_heart,
            'trapezoid': self._create_trapezoid,
            'spiral': self._create_spiral,
            
            # Head shapes
            'head_circle': self._create_head_circle,
            'head_oval': self._create_head_oval,
            'head_square': self._create_head_square,
            'head_heart': self._create_head_heart,
            'head_egg': self._create_head_egg,
            
            # Body parts
            'torso_cylinder': self._create_torso_cylinder,
            'torso_oval': self._create_torso_oval,
            'limb_tube': self._create_limb_tube,
            'hand_circle': self._create_hand_circle,
            'foot_oval': self._create_foot_oval,
            
            # Facial features
            'eye_circle': self._create_eye_circle,
            'eye_oval': self._create_eye_oval,
            'mouth_line': self._create_mouth_line,
            'mouth_smile': self._create_mouth_smile,
            'nose_dot': self._create_nose_dot,
            'eyebrow_line': self._create_eyebrow_line
        }
    
    def _build_modifier_factory_map(self) -> Dict[str, callable]:
        """Build mapping of modifier names to application functions."""
        
        return {
            'squash_stretch': self._apply_squash_stretch,
            'taper': self._apply_taper,
            'bend': self._apply_bend,
            'twist': self._apply_twist,
            'corner_rounding': self._apply_corner_rounding,
            'edge_variation': self._apply_edge_variation,
            'sketchy_style': self._apply_sketchy_style,
            'wobbly_style': self._apply_wobbly_style,
            'clean_vector_style': self._apply_clean_vector_style,
            'geometric_style': self._apply_geometric_style,
            'scale': self._apply_scale,
            'rotate': self._apply_rotate
        }
    
    # Shape factory methods
    def _create_circle(self, dims: Dict[str, Any], center: Point) -> PointList:
        radius = dims.get('radius', dims.get('size', 1.0))
        segments = dims.get('segments', 16)
        return create_circle(center, radius, segments)
    
    def _create_ellipse(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 2.0)
        height = dims.get('height', 1.0)
        segments = dims.get('segments', 16)
        return create_ellipse(center, width, height, segments)
    
    def _create_rectangle(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 2.0)
        height = dims.get('height', 1.0)
        corner_radius = dims.get('corner_radius', 0.0)
        return create_rectangle(center, width, height, corner_radius)
    
    def _create_square(self, dims: Dict[str, Any], center: Point) -> PointList:
        size = dims.get('size', dims.get('width', 1.0))
        corner_radius = dims.get('corner_radius', 0.0)
        return create_rectangle(center, size, size, corner_radius)
    
    def _create_triangle(self, dims: Dict[str, Any], center: Point) -> PointList:
        base_width = dims.get('base_width', dims.get('width', 1.0))
        height = dims.get('height', 1.0)
        direction = dims.get('direction', 'up')
        return create_triangle_isosceles(center, base_width, height, direction)
    
    def _create_line(self, dims: Dict[str, Any], center: Point) -> PointList:
        start = dims.get('start', (center[0] - 0.5, center[1], center[2]))
        end = dims.get('end', (center[0] + 0.5, center[1], center[2]))
        segments = dims.get('segments', 1)
        return create_line(start, end, segments)
    
    def _create_arc(self, dims: Dict[str, Any], center: Point) -> PointList:
        radius = dims.get('radius', 1.0)
        start_angle = dims.get('start_angle', 0.0)
        end_angle = dims.get('end_angle', math.pi)
        segments = dims.get('segments', 16)
        return create_arc(center, radius, start_angle, end_angle, segments)
    
    def _create_bezier_curve(self, dims: Dict[str, Any], center: Point) -> PointList:
        start = dims.get('start', (center[0] - 1, center[1], center[2]))
        control1 = dims.get('control1', (center[0] - 0.5, center[1] + 0.5, center[2]))
        control2 = dims.get('control2', (center[0] + 0.5, center[1] + 0.5, center[2]))
        end = dims.get('end', (center[0] + 1, center[1], center[2]))
        segments = dims.get('segments', 20)
        return create_bezier_curve(start, control1, control2, end, segments)
    
    def _create_star(self, dims: Dict[str, Any], center: Point) -> PointList:
        outer_radius = dims.get('outer_radius', 1.0)
        inner_radius = dims.get('inner_radius', 0.5)
        points = dims.get('points', 5)
        return create_star(center, outer_radius, inner_radius, points)
    
    def _create_heart(self, dims: Dict[str, Any], center: Point) -> PointList:
        size = dims.get('size', 1.0)
        segments = dims.get('segments', 40)
        return create_heart(center, size, segments)
    
    def _create_trapezoid(self, dims: Dict[str, Any], center: Point) -> PointList:
        bottom_width = dims.get('bottom_width', 2.0)
        top_width = dims.get('top_width', 1.0)
        height = dims.get('height', 1.0)
        return create_trapezoid(center, bottom_width, top_width, height)
    
    def _create_spiral(self, dims: Dict[str, Any], center: Point) -> PointList:
        start_radius = dims.get('start_radius', 0.1)
        end_radius = dims.get('end_radius', 2.0)
        turns = dims.get('turns', 3.0)
        segments = dims.get('segments', 100)
        return create_spiral(center, start_radius, end_radius, turns, segments)
    
    # Head shape factories
    def _create_head_circle(self, dims: Dict[str, Any], center: Point) -> PointList:
        radius = dims.get('radius', 1.0)
        result = create_head_circle(center, radius)
        return result.get('outline', [])
    
    def _create_head_oval(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 1.6)
        height = dims.get('height', 2.0)
        result = create_head_oval_vertical(center, width, height)
        return result.get('outline', [])
    
    def _create_head_square(self, dims: Dict[str, Any], center: Point) -> PointList:
        size = dims.get('size', 1.8)
        corner_radius = dims.get('corner_radius', 0.2)
        result = create_head_square(center, size, corner_radius)
        return result.get('outline', [])
    
    def _create_head_heart(self, dims: Dict[str, Any], center: Point) -> PointList:
        size = dims.get('size', 1.5)
        result = create_head_heart(center, size)
        return result.get('outline', [])
    
    def _create_head_egg(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 1.4)
        height = dims.get('height', 1.8)
        pointedness = dims.get('pointedness', 0.3)
        result = create_head_egg(center, width, height, pointedness)
        return result.get('outline', [])
    
    # Body part factories
    def _create_torso_cylinder(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 1.0)
        height = dims.get('height', 2.0)
        result = create_torso_cylinder(center, width, height)
        return result.get('torso', [])
    
    def _create_torso_oval(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 1.2)
        height = dims.get('height', 1.8)
        result = create_torso_oval(center, width, height)
        return result.get('torso', [])
    
    def _create_limb_tube(self, dims: Dict[str, Any], center: Point) -> PointList:
        start_point = dims.get('start_point', (center[0], center[1] + 0.5, center[2]))
        end_point = dims.get('end_point', (center[0], center[1] - 0.5, center[2]))
        thickness = dims.get('thickness', 0.3)
        result = create_limb_tube(start_point, end_point, thickness)
        return result.get('limb', [])
    
    def _create_hand_circle(self, dims: Dict[str, Any], center: Point) -> PointList:
        size = dims.get('size', 0.25)
        result = create_hand_circle(center, size)
        return result.get('hand', [])
    
    def _create_foot_oval(self, dims: Dict[str, Any], center: Point) -> PointList:
        length = dims.get('length', 0.6)
        width = dims.get('width', 0.25)
        result = create_foot_oval(center, length, width)
        return result.get('foot', [])
    
    # Facial feature factories
    def _create_eye_circle(self, dims: Dict[str, Any], center: Point) -> PointList:
        size = dims.get('size', 0.3)
        result = create_eye_basic_circle(center, size)
        return result.get('outline', [])
    
    def _create_eye_oval(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 0.4)
        height = dims.get('height', 0.3)
        result = create_eye_oval(center, width, height)
        return result.get('outline', [])
    
    def _create_mouth_line(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 0.4)
        result = create_mouth_line(center, width)
        return result.get('outline', [])
    
    def _create_mouth_smile(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 0.5)
        curve_height = dims.get('curve_height', 0.15)
        result = create_mouth_smile(center, width, curve_height)
        return result.get('outline', [])
    
    def _create_nose_dot(self, dims: Dict[str, Any], center: Point) -> PointList:
        size = dims.get('size', 0.05)
        result = create_nose_dot(center, size)
        return result.get('outline', [])
    
    def _create_eyebrow_line(self, dims: Dict[str, Any], center: Point) -> PointList:
        width = dims.get('width', 0.4)
        thickness = dims.get('thickness', 0.02)
        result = create_eyebrow_line(center, width, thickness)
        return result.get('outline', [])
    
    # Modifier application methods
    def _apply_squash_stretch(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        x_scale = modifier.get('x_scale', 1.0)
        y_scale = modifier.get('y_scale', 1.0)
        z_scale = modifier.get('z_scale', 1.0)
        center = modifier.get('center')
        return apply_squash_stretch(geometry, x_scale, y_scale, z_scale, center)
    
    def _apply_taper(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        taper_factor = modifier.get('factor', 0.5)
        taper_axis = modifier.get('axis', 'y')
        taper_direction = modifier.get('direction', 'top')
        return apply_taper(geometry, taper_factor, taper_axis, taper_direction)
    
    def _apply_bend(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        bend_angle = modifier.get('angle', 0.3)
        bend_axis = modifier.get('axis', 'y')
        bend_origin = modifier.get('origin', 0.0)
        return apply_bend(geometry, bend_angle, bend_axis, bend_origin)
    
    def _apply_twist(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        twist_angle = modifier.get('angle', 0.1)
        twist_axis = modifier.get('axis', 'z')
        twist_center = modifier.get('center')
        return apply_twist(geometry, twist_angle, twist_axis, twist_center)
    
    def _apply_corner_rounding(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        corner_radius = modifier.get('radius', 0.1)
        corner_segments = modifier.get('segments', 4)
        return apply_corner_rounding(geometry, corner_radius, corner_segments)
    
    def _apply_edge_variation(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        variation_amount = modifier.get('amount', 0.05)
        seed = modifier.get('seed')
        return apply_edge_variation(geometry, variation_amount, seed)
    
    def _apply_sketchy_style(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        roughness = modifier.get('roughness', 0.02)
        multiple_strokes = modifier.get('multiple_strokes', False)
        seed = modifier.get('seed')
        return apply_sketchy_style(geometry, roughness, multiple_strokes, seed)
    
    def _apply_wobbly_style(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        frequency = modifier.get('frequency', 3.0)
        amplitude = modifier.get('amplitude', 0.05)
        return apply_wobbly_style(geometry, frequency, amplitude)
    
    def _apply_clean_vector_style(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        smoothing_iterations = modifier.get('smoothing_iterations', 2)
        smoothing_strength = modifier.get('smoothing_strength', 0.3)
        return apply_clean_vector_style(geometry, smoothing_iterations, smoothing_strength)
    
    def _apply_geometric_style(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        angle_threshold = modifier.get('angle_threshold', math.pi / 8)
        return apply_geometric_style(geometry, angle_threshold)
    
    def _apply_scale(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        scale_factor = modifier.get('factor', 1.0)
        center = modifier.get('center', (0, 0, 0))
        return scale_points(geometry, scale_factor, center)
    
    def _apply_rotate(self, geometry: PointList, modifier: Dict[str, Any]) -> PointList:
        angle = modifier.get('angle', 0.0)
        center = modifier.get('center', (0, 0, 0))
        return rotate_points_2d(geometry, angle, center)

# Convenience function for external use
def execute_geometry_instructions(
    instructions: List[GeometryInstruction],
    global_context: Optional[Dict[str, Any]] = None
) -> List[ComponentResult]:
    """
    Convenience function to execute geometry instructions.
    
    Args:
        instructions: List of geometry instruction dictionaries
        global_context: Optional global settings
        
    Returns:
        List of component results
    """
    executor = InstructionExecutor()
    return executor.execute_instructions(instructions, global_context)

if __name__ == "__main__":
    # Example usage
    sample_instructions = [
        {
            'name': 'throne_seat',
            'base_shape': 'rectangle',
            'dimensions': {'width': 1.2, 'height': 0.1, 'depth': 1.0},
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.05},
                {'type': 'sketchy_style', 'roughness': 0.02}
            ],
            'material': 'dark_wood',
            'position': [0, 0, 0]
        },
        {
            'name': 'golden_studs',
            'base_shape': 'circle',
            'dimensions': {'radius': 0.03},
            'modifiers': [
                {'type': 'clean_vector_style'}
            ],
            'material': 'gold',
            'position': [0, 0, 0],
            'instances': 12,
            'pattern': 'edge_distribution'
        }
    ]
    
    # Execute instructions
    results = execute_geometry_instructions(
        sample_instructions,
        global_context={'style': 'cartoon', 'scale': 1.0}
    )
    
    # Print results
    for result in results:
        print(f"Component: {result.name}")
        print(f"  Geometry points: {len(result.geometry)}")
        print(f"  Material: {result.material}")
        print(f"  Bounds: {result.metadata['bounds']}")
        print(f"  Errors: {len([e for e in result.metadata.get('error', [])])}")
        print()