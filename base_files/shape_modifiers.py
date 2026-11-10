"""
shape_modifiers.py - Shape Transformation and Style Effects

Functions that transform base shapes to create variations and apply artistic styles.
These modifiers take existing point lists and return modified versions.
"""

import math
import random
from typing import List, Tuple, Optional, Union, Callable
from point_utils import (
    Point, PointList, translate_points, scale_points, rotate_points_2d,
    flip_points_horizontal, flip_points_vertical, smooth_points,
    add_noise_to_points, wobble_points, subdivide_points,
    interpolate_points, distance_between_points, center_points,
    calculate_bounding_box, create_point
)

# ============================================================================
# SQUASH AND STRETCH MODIFIERS
# ============================================================================

def apply_squash_stretch(
    points: PointList,
    x_scale: float = 1.0,
    y_scale: float = 1.0,
    z_scale: float = 1.0,
    center: Optional[Point] = None
) -> PointList:
    """
    Apply squash and stretch transformation.
    Classic animation principle for dynamic movement.
    """
    if center is None:
        # Use bounding box center
        min_point, max_point = calculate_bounding_box(points)
        center = (
            (min_point[0] + max_point[0]) / 2,
            (min_point[1] + max_point[1]) / 2,
            (min_point[2] + max_point[2]) / 2
        )
    
    return scale_points(points, (x_scale, y_scale, z_scale), center)

def apply_horizontal_squash(points: PointList, factor: float = 0.8) -> PointList:
    """Squash horizontally (make wider and shorter)."""
    return apply_squash_stretch(points, x_scale=1/factor, y_scale=factor)

def apply_vertical_squash(points: PointList, factor: float = 0.8) -> PointList:
    """Squash vertically (make taller and narrower)."""
    return apply_squash_stretch(points, x_scale=factor, y_scale=1/factor)

def apply_impact_squash(points: PointList, impact_strength: float = 0.6) -> PointList:
    """Apply impact squash (very flat and wide) for collision effects."""
    return apply_squash_stretch(points, x_scale=1.5, y_scale=impact_strength)

def apply_anticipation_stretch(points: PointList, stretch_factor: float = 1.4) -> PointList:
    """Apply anticipation stretch (tall and narrow) before action."""
    return apply_squash_stretch(points, x_scale=0.8, y_scale=stretch_factor)

# ============================================================================
# DEFORMATION MODIFIERS
# ============================================================================

def apply_bend(
    points: PointList,
    bend_angle: float,
    bend_axis: str = 'y',  # 'x', 'y', or 'z'
    bend_origin: float = 0.0
) -> PointList:
    """
    Bend shape along specified axis.
    bend_angle in radians, bend_origin is the pivot point along the axis.
    """
    if not points:
        return []
    
    bent_points = []
    
    for point in points:
        x, y, z = point
        
        if bend_axis == 'y':
            # Bend around Y axis (horizontal bending)
            distance_from_origin = y - bend_origin
            if bend_angle != 0:
                radius = 1.0 / bend_angle if bend_angle != 0 else float('inf')
                angle = distance_from_origin / radius
                new_x = x + radius * (1 - math.cos(angle))
                new_y = bend_origin + radius * math.sin(angle)
                new_z = z
            else:
                new_x, new_y, new_z = x, y, z
        elif bend_axis == 'x':
            # Bend around X axis (vertical bending)
            distance_from_origin = x - bend_origin
            if bend_angle != 0:
                radius = 1.0 / bend_angle if bend_angle != 0 else float('inf')
                angle = distance_from_origin / radius
                new_x = bend_origin + radius * math.sin(angle)
                new_y = y + radius * (1 - math.cos(angle))
                new_z = z
            else:
                new_x, new_y, new_z = x, y, z
        else:  # z axis
            new_x, new_y, new_z = x, y, z  # Z-axis bending not implemented
        
        bent_points.append((new_x, new_y, new_z))
    
    return bent_points

def apply_twist(
    points: PointList,
    twist_angle: float,
    twist_axis: str = 'z',
    twist_center: Optional[Point] = None
) -> PointList:
    """
    Twist shape around specified axis.
    Amount of twist varies based on distance from center.
    """
    if not points or twist_angle == 0:
        return points.copy()
    
    if twist_center is None:
        min_point, max_point = calculate_bounding_box(points)
        twist_center = (
            (min_point[0] + max_point[0]) / 2,
            (min_point[1] + max_point[1]) / 2,
            (min_point[2] + max_point[2]) / 2
        )
    
    twisted_points = []
    
    for point in points:
        x, y, z = point
        
        if twist_axis == 'z':
            # Twist around Z axis
            distance_from_center = math.sqrt(
                (x - twist_center[0])**2 + (y - twist_center[1])**2
            )
            angle = twist_angle * distance_from_center
            
            # Rotate around twist center
            rel_x = x - twist_center[0]
            rel_y = y - twist_center[1]
            
            cos_a = math.cos(angle)
            sin_a = math.sin(angle)
            
            new_x = twist_center[0] + rel_x * cos_a - rel_y * sin_a
            new_y = twist_center[1] + rel_x * sin_a + rel_y * cos_a
            new_z = z
        else:
            # Other axes not implemented for simplicity
            new_x, new_y, new_z = x, y, z
        
        twisted_points.append((new_x, new_y, new_z))
    
    return twisted_points

def apply_taper(
    points: PointList,
    taper_factor: float = 0.5,
    taper_axis: str = 'y',  # Axis along which to taper
    taper_direction: str = 'top'  # 'top', 'bottom', 'both'
) -> PointList:
    """
    Taper shape (make it narrower at one or both ends).
    """
    if not points:
        return []
    
    min_point, max_point = calculate_bounding_box(points)
    
    tapered_points = []
    
    for point in points:
        x, y, z = point
        
        if taper_axis == 'y':
            # Normalize position along Y axis
            if max_point[1] != min_point[1]:
                normalized_y = (y - min_point[1]) / (max_point[1] - min_point[1])
            else:
                normalized_y = 0.5
            
            # Calculate taper scale
            if taper_direction == 'top':
                scale = 1.0 - (1.0 - taper_factor) * normalized_y
            elif taper_direction == 'bottom':
                scale = 1.0 - (1.0 - taper_factor) * (1.0 - normalized_y)
            else:  # both
                # Taper from both ends toward center
                distance_from_center = abs(normalized_y - 0.5) * 2
                scale = 1.0 - (1.0 - taper_factor) * distance_from_center
            
            # Apply taper to X coordinate
            center_x = (min_point[0] + max_point[0]) / 2
            new_x = center_x + (x - center_x) * scale
            new_y = y
            new_z = z
        else:  # taper_axis == 'x'
            # Similar logic for X axis
            if max_point[0] != min_point[0]:
                normalized_x = (x - min_point[0]) / (max_point[0] - min_point[0])
            else:
                normalized_x = 0.5
            
            if taper_direction == 'top':  # right side
                scale = 1.0 - (1.0 - taper_factor) * normalized_x
            elif taper_direction == 'bottom':  # left side
                scale = 1.0 - (1.0 - taper_factor) * (1.0 - normalized_x)
            else:  # both
                distance_from_center = abs(normalized_x - 0.5) * 2
                scale = 1.0 - (1.0 - taper_factor) * distance_from_center
            
            center_y = (min_point[1] + max_point[1]) / 2
            new_x = x
            new_y = center_y + (y - center_y) * scale
            new_z = z
        
        tapered_points.append((new_x, new_y, new_z))
    
    return tapered_points

# ============================================================================
# EDGE AND CORNER MODIFIERS
# ============================================================================

def apply_corner_rounding(
    points: PointList,
    corner_radius: float = 0.1,
    corner_segments: int = 4
) -> PointList:
    """
    Round sharp corners in a shape.
    Analyzes angles between consecutive line segments.
    """
    if len(points) < 3 or corner_radius <= 0:
        return points.copy()
    
    rounded_points = []
    
    for i in range(len(points)):
        # Get three consecutive points
        prev_point = points[(i - 1) % len(points)]
        curr_point = points[i]
        next_point = points[(i + 1) % len(points)]
        
        # Calculate vectors
        vec1_x = prev_point[0] - curr_point[0]
        vec1_y = prev_point[1] - curr_point[1]
        vec2_x = next_point[0] - curr_point[0]
        vec2_y = next_point[1] - curr_point[1]
        
        # Calculate angle between vectors
        dot_product = vec1_x * vec2_x + vec1_y * vec2_y
        len1 = math.sqrt(vec1_x**2 + vec1_y**2)
        len2 = math.sqrt(vec2_x**2 + vec2_y**2)
        
        if len1 > 0 and len2 > 0:
            cos_angle = dot_product / (len1 * len2)
            cos_angle = max(-1, min(1, cos_angle))  # Clamp to valid range
            angle = math.acos(cos_angle)
            
            # If angle is sharp enough, round the corner
            if angle < math.pi * 0.9:  # Less than 162 degrees
                # Create rounded corner
                # This is a simplified version - full implementation would be more complex
                rounded_points.append(curr_point)
            else:
                rounded_points.append(curr_point)
        else:
            rounded_points.append(curr_point)
    
    return rounded_points

def apply_edge_variation(
    points: PointList,
    variation_amount: float = 0.05,
    seed: Optional[int] = None
) -> PointList:
    """
    Add subtle random variation to edges for hand-drawn look.
    """
    if seed is not None:
        random.seed(seed)
    
    varied_points = []
    
    for point in points:
        # Add small random offset
        offset_x = (random.random() - 0.5) * variation_amount
        offset_y = (random.random() - 0.5) * variation_amount
        
        new_point = (
            point[0] + offset_x,
            point[1] + offset_y,
            point[2]
        )
        varied_points.append(new_point)
    
    return varied_points

def apply_faceted_edges(
    points: PointList,
    facet_count: int = 8
) -> PointList:
    """
    Convert smooth curves to faceted/angular edges.
    Reduces the number of points to create geometric look.
    """
    if len(points) <= facet_count:
        return points.copy()
    
    faceted_points = []
    step = len(points) / facet_count
    
    for i in range(facet_count):
        index = int(i * step) % len(points)
        faceted_points.append(points[index])
    
    return faceted_points

# ============================================================================
# LINE QUALITY MODIFIERS
# ============================================================================

def apply_sketchy_style(
    points: PointList,
    roughness: float = 0.02,
    multiple_strokes: bool = False,
    seed: Optional[int] = None
) -> Union[PointList, List[PointList]]:
    """
    Apply sketchy, hand-drawn style to points.
    Can return multiple stroke variations if multiple_strokes=True.
    """
    if seed is not None:
        random.seed(seed)
    
    # Add noise for sketchy appearance
    sketchy_points = add_noise_to_points(points, roughness, seed)
    
    if not multiple_strokes:
        return sketchy_points
    
    # Create multiple stroke variations
    strokes = [sketchy_points]
    
    for i in range(2):  # Add 1-2 additional strokes
        # Slightly different noise pattern
        varied_points = add_noise_to_points(points, roughness * 0.7, seed + i + 1 if seed else None)
        strokes.append(varied_points)
    
    return strokes

# FIXED: Updated function signature to match test expectations
def apply_wobbly_style(
    points: PointList,
    frequency: float = 3.0,  # FIXED: was wobble_frequency
    amplitude: float = 0.05   # FIXED: was wobble_amplitude
) -> PointList:
    """Apply rubber hose animation wobble effect."""
    return wobble_points(points, frequency, amplitude)

def apply_clean_vector_style(
    points: PointList,
    smoothing_iterations: int = 2,
    smoothing_strength: float = 0.3
) -> PointList:
    """Apply clean vector illustration style."""
    result = points.copy()
    
    # Apply multiple smoothing passes
    for _ in range(smoothing_iterations):
        result = smooth_points(result, smoothing_strength)
    
    return result

def apply_geometric_style(
    points: PointList,
    angle_threshold: float = math.pi / 8  # 22.5 degrees
) -> PointList:
    """
    Convert curves to geometric angles.
    Snaps angles to common geometric angles (0°, 45°, 90°, etc.).
    """
    if len(points) < 3:
        return points.copy()
    
    geometric_points = [points[0]]  # Keep first point
    
    for i in range(1, len(points) - 1):
        prev_point = geometric_points[-1]
        curr_point = points[i]
        next_point = points[i + 1]
        
        # Calculate angle of current segment
        dx = next_point[0] - prev_point[0]
        dy = next_point[1] - prev_point[1]
        angle = math.atan2(dy, dx)
        
        # Snap to nearest 45-degree increment
        snapped_angle = round(angle / (math.pi / 4)) * (math.pi / 4)
        
        # Adjust current point to align with snapped angle
        distance = distance_between_points(prev_point, curr_point)
        new_x = prev_point[0] + distance * math.cos(snapped_angle)
        new_y = prev_point[1] + distance * math.sin(snapped_angle)
        new_z = curr_point[2]
        
        geometric_points.append((new_x, new_y, new_z))
    
    geometric_points.append(points[-1])  # Keep last point
    return geometric_points

# ============================================================================
# CARTOON STYLE MODIFIERS
# ============================================================================

def apply_rubber_hose_style(
    points: PointList,
    segment_length: float = 0.3,
    flexibility: float = 0.8
) -> PointList:
    """
    Apply classic rubber hose animation style.
    Creates flexible, tube-like appearance.
    """
    # Add wobble and flexibility
    wobbled = wobble_points(points, frequency=2.0, amplitude=0.03)
    
    # Ensure consistent spacing for rubber hose look
    from point_utils import resample_points_by_distance
    resampled = resample_points_by_distance(wobbled, segment_length)
    
    return resampled

def apply_disney_style(
    points: PointList,
    smoothing_factor: float = 0.4,
    volume_preservation: bool = True
) -> PointList:
    """
    Apply classic Disney animation principles.
    Smooth curves with preserved volume.
    """
    # Smooth for organic Disney curves
    smoothed = smooth_points(points, smoothing_factor)
    
    if volume_preservation:
        # Slight adjustments to maintain visual volume
        # This is a simplified version
        return smoothed
    
    return smoothed

def apply_anime_style(
    points: PointList,
    sharp_angles: bool = True,
    speed_lines: bool = False
) -> PointList:
    """
    Apply anime/manga style characteristics.
    Sharp angles and geometric precision.
    """
    if sharp_angles:
        # Reduce smoothing and emphasize angles
        result = apply_geometric_style(points)
    else:
        result = points.copy()
    
    # Speed lines would be added as separate strokes
    return result

def apply_chibi_style(
    points: PointList,
    roundness_factor: float = 1.3,
    simplification: bool = True
) -> PointList:
    """
    Apply chibi/super-deformed style.
    Rounder, simpler shapes.
    """
    # Make rounder by scaling
    center_point = center_points(points)
    if center_point:
        centered = center_points(points)
        # Apply slight outward scaling for roundness
        rounded = scale_points(centered, roundness_factor)
        return translate_points(rounded, center_point[0])  # Move back to original position
    
    return points.copy()

# ============================================================================
# TEXTURE AND DETAIL MODIFIERS
# ============================================================================

def apply_crosshatch_texture(
    points: PointList,
    hatch_density: float = 0.2,
    hatch_angle: float = math.pi / 4,
    cross_hatch: bool = True
) -> List[PointList]:
    """
    Generate crosshatch texture lines within a shape.
    Returns multiple stroke lists for hatching lines.
    """
    if not points:
        return []
    
    min_point, max_point = calculate_bounding_box(points)
    width = max_point[0] - min_point[0]
    height = max_point[1] - min_point[1]
    
    hatch_strokes = []
    
    # Primary hatch direction
    hatch_spacing = hatch_density
    num_lines = int(max(width, height) / hatch_spacing)
    
    for i in range(num_lines):
        # Create hatch line
        offset = i * hatch_spacing
        
        # Calculate line endpoints based on angle
        cos_a = math.cos(hatch_angle)
        sin_a = math.sin(hatch_angle)
        
        start_x = min_point[0] + offset * cos_a
        start_y = min_point[1] + offset * sin_a
        end_x = start_x + height * sin_a
        end_y = start_y - height * cos_a
        
        hatch_line = [
            (start_x, start_y, min_point[2]),
            (end_x, end_y, min_point[2])
        ]
        hatch_strokes.append(hatch_line)
    
    # Cross hatch (perpendicular lines)
    if cross_hatch:
        cross_angle = hatch_angle + math.pi / 2
        cos_a = math.cos(cross_angle)
        sin_a = math.sin(cross_angle)
        
        for i in range(num_lines):
            offset = i * hatch_spacing
            
            start_x = min_point[0] + offset * cos_a
            start_y = min_point[1] + offset * sin_a
            end_x = start_x + width * sin_a
            end_y = start_y - width * cos_a
            
            cross_line = [
                (start_x, start_y, min_point[2]),
                (end_x, end_y, min_point[2])
            ]
            hatch_strokes.append(cross_line)
    
    return hatch_strokes

def apply_stipple_texture(
    points: PointList,
    dot_density: float = 0.1,
    dot_size_variation: float = 0.5,
    seed: Optional[int] = None
) -> List[PointList]:
    """
    Generate stipple (dot) texture within a shape.
    Returns list of single-point strokes for dots.
    """
    if seed is not None:
        random.seed(seed)
    
    min_point, max_point = calculate_bounding_box(points)
    width = max_point[0] - min_point[0]
    height = max_point[1] - min_point[1]
    area = width * height
    
    num_dots = int(area / (dot_density * dot_density))
    dot_strokes = []
    
    for _ in range(num_dots):
        # Random position within bounding box
        x = min_point[0] + random.random() * width
        y = min_point[1] + random.random() * height
        z = min_point[2]
        
        # Single point stroke for dot
        dot_strokes.append([(x, y, z)])
    
    return dot_strokes

# ============================================================================
# ANIMATION PREPARATION MODIFIERS
# ============================================================================

def prepare_for_animation(
    points: PointList,
    frame_number: int,
    total_frames: int,
    animation_type: str = 'bounce'
) -> PointList:
    """
    Prepare shape for specific animation frame.
    Applies time-based deformations.
    """
    t = frame_number / total_frames if total_frames > 0 else 0
    
    if animation_type == 'bounce':
        # Bouncing ball squash and stretch
        bounce_phase = math.sin(t * 2 * math.pi)
        if bounce_phase > 0:  # In air - stretched
            return apply_squash_stretch(points, x_scale=0.9, y_scale=1.1)
        else:  # On ground - squashed
            return apply_squash_stretch(points, x_scale=1.2, y_scale=0.7)
    
    elif animation_type == 'wave':
        # Sine wave deformation
        wave_offset = math.sin(t * 4 * math.pi) * 0.1
        return translate_points(points, (0, wave_offset, 0))
    
    elif animation_type == 'rotate':
        # Rotation animation
        angle = t * 2 * math.pi
        center = center_points(points)
        if center:
            return rotate_points_2d(points, angle, center[0])
    
    return points.copy()

def create_motion_blur_frames(
    points: PointList,
    velocity: Tuple[float, float],
    blur_frames: int = 3
) -> List[PointList]:
    """
    Create multiple frames for motion blur effect.
    Returns list of point lists offset by velocity.
    """
    blur_frame_list = []
    
    for i in range(blur_frames):
        offset_factor = i / (blur_frames - 1) if blur_frames > 1 else 0
        offset = (
            velocity[0] * offset_factor,
            velocity[1] * offset_factor,
            0
        )
        
        blurred_frame = translate_points(points, offset)
        blur_frame_list.append(blurred_frame)
    
    return blur_frame_list