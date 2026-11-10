"""
point_utils.py - Core Point Manipulation Utilities

Fundamental functions for working with 2D/3D points in cartoon creation.
All points are represented as tuples (x, y, z) where z=0 for 2D work.
"""

import math
from typing import List, Tuple, Optional, Union

# Type aliases for clarity
Point = Tuple[float, float, float]
Point2D = Tuple[float, float]
PointList = List[Point]

# ============================================================================
# BASIC POINT OPERATIONS
# ============================================================================

def point_2d_to_3d(point: Point2D, z: float = 0.0) -> Point:
    """Convert 2D point to 3D point with specified z value."""
    return (point[0], point[1], z)

def point_3d_to_2d(point: Point) -> Point2D:
    """Convert 3D point to 2D point (ignoring z component)."""
    return (point[0], point[1])

def create_point(x: float, y: float, z: float = 0.0) -> Point:
    """Create a 3D point from coordinates."""
    return (x, y, z)

def distance_between_points(p1: Point, p2: Point) -> float:
    """Calculate Euclidean distance between two points."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dz = p2[2] - p1[2]
    return math.sqrt(dx*dx + dy*dy + dz*dz)

def midpoint(p1: Point, p2: Point) -> Point:
    """Calculate midpoint between two points."""
    return (
        (p1[0] + p2[0]) / 2,
        (p1[1] + p2[1]) / 2,
        (p1[2] + p2[2]) / 2
    )

# ============================================================================
# POINT LIST OPERATIONS
# ============================================================================

def translate_points(points: PointList, offset: Point) -> PointList:
    """Translate all points by the given offset."""
    return [(p[0] + offset[0], p[1] + offset[1], p[2] + offset[2]) for p in points]

def scale_points(points: PointList, scale: Union[float, Tuple[float, float, float]], 
                center: Point = (0, 0, 0)) -> PointList:
    """
    Scale points around a center point.
    scale can be a single float or (x_scale, y_scale, z_scale) tuple.
    """
    if isinstance(scale, (int, float)):
        sx = sy = sz = scale
    else:
        sx, sy, sz = scale
    
    scaled = []
    for p in points:
        # Translate to origin relative to center
        rel_x = p[0] - center[0]
        rel_y = p[1] - center[1]
        rel_z = p[2] - center[2]
        
        # Scale
        scaled_x = rel_x * sx
        scaled_y = rel_y * sy
        scaled_z = rel_z * sz
        
        # Translate back
        final_x = scaled_x + center[0]
        final_y = scaled_y + center[1]
        final_z = scaled_z + center[2]
        
        scaled.append((final_x, final_y, final_z))
    
    return scaled

def rotate_points_2d(points: PointList, angle: float, center: Point = (0, 0, 0)) -> PointList:
    """
    Rotate points around center point in 2D (around Z axis).
    angle is in radians.
    """
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    
    rotated = []
    for p in points:
        # Translate to origin relative to center
        rel_x = p[0] - center[0]
        rel_y = p[1] - center[1]
        
        # Rotate
        new_x = rel_x * cos_a - rel_y * sin_a
        new_y = rel_x * sin_a + rel_y * cos_a
        
        # Translate back
        final_x = new_x + center[0]
        final_y = new_y + center[1]
        
        rotated.append((final_x, final_y, p[2]))
    
    return rotated

def flip_points_horizontal(points: PointList, center_x: float = 0.0) -> PointList:
    """Flip points horizontally around a vertical axis."""
    return [(2 * center_x - p[0], p[1], p[2]) for p in points]

def flip_points_vertical(points: PointList, center_y: float = 0.0) -> PointList:
    """Flip points vertically around a horizontal axis."""
    return [(p[0], 2 * center_y - p[1], p[2]) for p in points]

# ============================================================================
# SMOOTHING AND CURVE OPERATIONS
# ============================================================================

def smooth_points(points: PointList, strength: float = 0.5) -> PointList:
    """
    Apply smoothing to a list of points.
    strength: 0.0 = no smoothing, 1.0 = maximum smoothing
    """
    if len(points) <= 2:
        return points.copy()
    
    smoothed = [points[0]]  # Keep first point unchanged
    
    for i in range(1, len(points) - 1):
        prev_point = points[i - 1]
        curr_point = points[i]
        next_point = points[i + 1]
        
        # Calculate average of neighbors
        avg_x = (prev_point[0] + next_point[0]) / 2
        avg_y = (prev_point[1] + next_point[1]) / 2
        avg_z = (prev_point[2] + next_point[2]) / 2
        
        # Interpolate between current and average
        new_x = curr_point[0] * (1 - strength) + avg_x * strength
        new_y = curr_point[1] * (1 - strength) + avg_y * strength
        new_z = curr_point[2] * (1 - strength) + avg_z * strength
        
        smoothed.append((new_x, new_y, new_z))
    
    smoothed.append(points[-1])  # Keep last point unchanged
    return smoothed

def add_noise_to_points(points: PointList, amplitude: float = 0.1, 
                       seed: Optional[int] = None) -> PointList:
    """
    Add random noise to points for sketchy/hand-drawn effect.
    amplitude: maximum displacement distance
    """
    import random
    if seed is not None:
        random.seed(seed)
    
    noisy = []
    for p in points:
        noise_x = (random.random() - 0.5) * 2 * amplitude
        noise_y = (random.random() - 0.5) * 2 * amplitude
        noise_z = (random.random() - 0.5) * 2 * amplitude * 0.1  # Less noise in Z
        
        noisy.append((p[0] + noise_x, p[1] + noise_y, p[2] + noise_z))
    
    return noisy

def wobble_points(points: PointList, frequency: float = 1.0, 
                 amplitude: float = 0.1) -> PointList:
    """
    Apply sinusoidal wobble to points for rubber hose animation effect.
    frequency: how many wobbles per unit length
    amplitude: maximum displacement
    """
    wobbled = []
    for i, p in enumerate(points):
        t = i / len(points) if len(points) > 1 else 0
        wobble_offset = math.sin(t * frequency * 2 * math.pi) * amplitude
        
        # Apply wobble perpendicular to the line direction if possible
        if i < len(points) - 1:
            # Calculate perpendicular direction
            next_p = points[i + 1]
            dx = next_p[0] - p[0]
            dy = next_p[1] - p[1]
            length = math.sqrt(dx*dx + dy*dy)
            
            if length > 0:
                perp_x = -dy / length * wobble_offset
                perp_y = dx / length * wobble_offset
            else:
                perp_x = perp_y = 0
        else:
            perp_x = perp_y = wobble_offset
        
        wobbled.append((p[0] + perp_x, p[1] + perp_y, p[2]))
    
    return wobbled

# ============================================================================
# INTERPOLATION AND SUBDIVISION
# ============================================================================

def interpolate_points(p1: Point, p2: Point, t: float) -> Point:
    """
    Linear interpolation between two points.
    t=0 returns p1, t=1 returns p2
    """
    return (
        p1[0] + (p2[0] - p1[0]) * t,
        p1[1] + (p2[1] - p1[1]) * t,
        p1[2] + (p2[2] - p1[2]) * t
    )

def subdivide_points(points: PointList, subdivisions: int = 1) -> PointList:
    """
    Add intermediate points between existing points.
    subdivisions: number of points to add between each pair
    """
    if len(points) <= 1:
        return points.copy()
    
    result = [points[0]]
    
    for i in range(len(points) - 1):
        p1 = points[i]
        p2 = points[i + 1]
        
        # Add subdivided points
        for j in range(1, subdivisions + 1):
            t = j / (subdivisions + 1)
            interpolated = interpolate_points(p1, p2, t)
            result.append(interpolated)
        
        result.append(p2)
    
    return result

def resample_points_by_distance(points: PointList, target_distance: float) -> PointList:
    """
    Resample points to maintain approximately uniform spacing.
    target_distance: desired distance between consecutive points
    """
    if len(points) <= 1:
        return points.copy()
    
    result = [points[0]]
    accumulated_distance = 0.0
    
    for i in range(1, len(points)):
        prev_point = points[i - 1]
        curr_point = points[i]
        segment_distance = distance_between_points(prev_point, curr_point)
        
        accumulated_distance += segment_distance
        
        # Add points at target_distance intervals
        while accumulated_distance >= target_distance:
            # Calculate how far back we need to go
            overshoot = accumulated_distance - target_distance
            position_on_segment = (segment_distance - overshoot) / segment_distance
            
            if position_on_segment >= 0 and position_on_segment <= 1:
                new_point = interpolate_points(prev_point, curr_point, position_on_segment)
                result.append(new_point)
            
            accumulated_distance -= target_distance
    
    # Always include the last point
    if len(result) == 0 or result[-1] != points[-1]:
        result.append(points[-1])
    
    return result

# ============================================================================
# GEOMETRIC UTILITIES
# ============================================================================

def calculate_bounding_box(points: PointList) -> Tuple[Point, Point]:
    """
    Calculate axis-aligned bounding box of points.
    Returns (min_point, max_point)
    """
    if not points:
        return ((0, 0, 0), (0, 0, 0))
    
    min_x = min_y = min_z = float('inf')
    max_x = max_y = max_z = float('-inf')
    
    for p in points:
        min_x = min(min_x, p[0])
        min_y = min(min_y, p[1])
        min_z = min(min_z, p[2])
        max_x = max(max_x, p[0])
        max_y = max(max_y, p[1])
        max_z = max(max_z, p[2])
    
    return ((min_x, min_y, min_z), (max_x, max_y, max_z))

def center_points(points: PointList) -> PointList:
    """Center points around origin (0,0,0)."""
    if not points:
        return []
    
    min_point, max_point = calculate_bounding_box(points)
    center = (
        (min_point[0] + max_point[0]) / 2,
        (min_point[1] + max_point[1]) / 2,
        (min_point[2] + max_point[2]) / 2
    )
    
    return translate_points(points, (-center[0], -center[1], -center[2]))

def normalize_points_to_unit_size(points: PointList) -> PointList:
    """Scale points so the largest dimension becomes 1.0 unit."""
    if not points:
        return []
    
    min_point, max_point = calculate_bounding_box(points)
    
    width = max_point[0] - min_point[0]
    height = max_point[1] - min_point[1]
    depth = max_point[2] - min_point[2]
    
    max_dimension = max(width, height, depth)
    
    if max_dimension == 0:
        return points.copy()
    
    scale_factor = 1.0 / max_dimension
    center = (
        (min_point[0] + max_point[0]) / 2,
        (min_point[1] + max_point[1]) / 2,
        (min_point[2] + max_point[2]) / 2
    )
    
    return scale_points(points, scale_factor, center)

# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def reverse_points(points: PointList) -> PointList:
    """Reverse the order of points in a list."""
    return list(reversed(points))

def close_shape(points: PointList) -> PointList:
    """Add the first point to the end to close a shape."""
    if not points:
        return []
    
    if points[0] == points[-1]:
        return points.copy()  # Already closed
    
    return points + [points[0]]

def remove_duplicate_points(points: PointList, tolerance: float = 1e-6) -> PointList:
    """Remove consecutive duplicate points within tolerance."""
    if len(points) <= 1:
        return points.copy()
    
    cleaned = [points[0]]
    
    for i in range(1, len(points)):
        if distance_between_points(points[i], cleaned[-1]) > tolerance:
            cleaned.append(points[i])
    
    return cleaned

def combine_point_lists(*point_lists: PointList) -> PointList:
    """Combine multiple point lists into one."""
    result = []
    for point_list in point_lists:
        result.extend(point_list)
    return result