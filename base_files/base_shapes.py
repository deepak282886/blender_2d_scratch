"""
base_shapes.py - Fundamental Geometric Shape Generators

Creates the basic geometric primitives that form the foundation of all cartoon assets.
All shapes return lists of 3D points that can be used with Grease Pencil strokes.
"""

import math
from typing import List, Tuple, Optional, Union
from point_utils import Point, PointList, create_point

# ============================================================================
# CIRCLES AND ELLIPSES
# ============================================================================

def create_circle(
    center: Point = (0, 0, 0),
    radius: float = 1.0,
    segments: int = 16,
    start_angle: float = 0.0,
    end_angle: float = 2 * math.pi
) -> PointList:
    """
    Create a circle or arc.
    
    Args:
        center: Center point of circle
        radius: Radius of circle
        segments: Number of line segments (higher = smoother)
        start_angle: Starting angle in radians (0 = right)
        end_angle: Ending angle in radians (2*pi = full circle)
    """
    points = []
    angle_range = end_angle - start_angle
    
    for i in range(segments + 1):
        t = i / segments if segments > 0 else 0
        angle = start_angle + t * angle_range
        
        x = center[0] + radius * math.cos(angle)
        y = center[1] + radius * math.sin(angle)
        z = center[2]
        
        points.append((x, y, z))
    
    return points

def create_ellipse(
    center: Point = (0, 0, 0),
    width: float = 2.0,
    height: float = 1.0,
    segments: int = 16,
    rotation: float = 0.0
) -> PointList:
    """
    Create an ellipse.
    
    Args:
        center: Center point of ellipse
        width: Width (horizontal diameter)
        height: Height (vertical diameter)
        segments: Number of line segments
        rotation: Rotation in radians
    """
    points = []
    
    for i in range(segments):
        angle = (i / segments) * 2 * math.pi
        
        # Create ellipse points
        x = (width / 2) * math.cos(angle)
        y = (height / 2) * math.sin(angle)
        
        # Apply rotation if needed
        if rotation != 0:
            cos_r = math.cos(rotation)
            sin_r = math.sin(rotation)
            x_rot = x * cos_r - y * sin_r
            y_rot = x * sin_r + y * cos_r
            x, y = x_rot, y_rot
        
        # Translate to center
        final_x = center[0] + x
        final_y = center[1] + y
        final_z = center[2]
        
        points.append((final_x, final_y, final_z))
    
    return points

def create_oval_vertical(
    center: Point = (0, 0, 0),
    radius: float = 1.0,
    stretch_factor: float = 1.5,
    segments: int = 16
) -> PointList:
    """Create a vertical oval (taller than wide)."""
    return create_ellipse(center, radius * 2, radius * 2 * stretch_factor, segments)

def create_oval_horizontal(
    center: Point = (0, 0, 0),
    radius: float = 1.0,
    stretch_factor: float = 1.5,
    segments: int = 16
) -> PointList:
    """Create a horizontal oval (wider than tall)."""
    return create_ellipse(center, radius * 2 * stretch_factor, radius * 2, segments)

def create_egg_shape(
    center: Point = (0, 0, 0),
    width: float = 1.0,
    height: float = 1.5,
    pointedness: float = 0.3,
    segments: int = 16,
    point_up: bool = True
) -> PointList:
    """
    Create an egg shape (pointed on one end).
    
    Args:
        pointedness: How pointed the narrow end is (0.0 = oval, 1.0 = very pointed)
        point_up: If True, point is at top; if False, point is at bottom
    """
    points = []
    
    for i in range(segments):
        angle = (i / segments) * 2 * math.pi
        
        # Basic ellipse
        x = (width / 2) * math.cos(angle)
        y_base = (height / 2) * math.sin(angle)
        
        # Modify y based on position to create egg shape
        if point_up:
            # Make top more pointed
            y_factor = 1.0 - pointedness * max(0, math.sin(angle))
        else:
            # Make bottom more pointed
            y_factor = 1.0 - pointedness * max(0, -math.sin(angle))
        
        y = y_base * y_factor
        
        final_x = center[0] + x
        final_y = center[1] + y
        final_z = center[2]
        
        points.append((final_x, final_y, final_z))
    
    return points

# ============================================================================
# RECTANGLES AND SQUARES
# ============================================================================

def create_rectangle(
    center: Point = (0, 0, 0),
    width: float = 2.0,
    height: float = 1.0,
    corner_radius: float = 0.0,
    corner_segments: int = 4
) -> PointList:
    """
    Create a rectangle or rounded rectangle.
    
    Args:
        corner_radius: Radius for rounded corners (0 = sharp corners)
        corner_segments: Number of segments per rounded corner
    """
    half_width = width / 2
    half_height = height / 2
    
    if corner_radius <= 0:
        # Sharp rectangle
        points = [
            (center[0] - half_width, center[1] - half_height, center[2]),  # Bottom-left
            (center[0] + half_width, center[1] - half_height, center[2]),  # Bottom-right
            (center[0] + half_width, center[1] + half_height, center[2]),  # Top-right
            (center[0] - half_width, center[1] + half_height, center[2])   # Top-left
        ]
        return points
    
    # Rounded rectangle
    # Clamp corner radius to prevent overlap
    max_radius = min(half_width, half_height)
    corner_radius = min(corner_radius, max_radius)
    
    points = []
    
    # Define corner centers
    corners = [
        (center[0] + half_width - corner_radius, center[1] - half_height + corner_radius),  # Bottom-right
        (center[0] + half_width - corner_radius, center[1] + half_height - corner_radius),  # Top-right
        (center[0] - half_width + corner_radius, center[1] + half_height - corner_radius),  # Top-left
        (center[0] - half_width + corner_radius, center[1] - half_height + corner_radius)   # Bottom-left
    ]
    
    # Starting angles for each corner (clockwise from bottom-right)
    start_angles = [3 * math.pi / 2, 0, math.pi / 2, math.pi]
    
    for i, (corner_center, start_angle) in enumerate(zip(corners, start_angles)):
        # Create quarter circle for each corner
        for j in range(corner_segments):
            angle = start_angle + (j / corner_segments) * (math.pi / 2)
            x = corner_center[0] + corner_radius * math.cos(angle)
            y = corner_center[1] + corner_radius * math.sin(angle)
            points.append((x, y, center[2]))
    
    return points

def create_square(
    center: Point = (0, 0, 0),
    size: float = 1.0,
    corner_radius: float = 0.0,
    corner_segments: int = 4
) -> PointList:
    """Create a square (rectangle with equal width and height)."""
    return create_rectangle(center, size, size, corner_radius, corner_segments)

def create_trapezoid(
    center: Point = (0, 0, 0),
    bottom_width: float = 2.0,
    top_width: float = 1.0,
    height: float = 1.0
) -> PointList:
    """Create a trapezoid (quadrilateral with two parallel sides)."""
    half_bottom = bottom_width / 2
    half_top = top_width / 2
    half_height = height / 2
    
    points = [
        (center[0] - half_bottom, center[1] - half_height, center[2]),  # Bottom-left
        (center[0] + half_bottom, center[1] - half_height, center[2]),  # Bottom-right
        (center[0] + half_top, center[1] + half_height, center[2]),     # Top-right
        (center[0] - half_top, center[1] + half_height, center[2])      # Top-left
    ]
    
    return points

def create_parallelogram(
    center: Point = (0, 0, 0),
    width: float = 2.0,
    height: float = 1.0,
    skew_angle: float = math.pi / 6  # 30 degrees
) -> PointList:
    """Create a parallelogram (rectangle skewed by an angle)."""
    half_width = width / 2
    half_height = height / 2
    skew_offset = half_height * math.tan(skew_angle)
    
    points = [
        (center[0] - half_width - skew_offset, center[1] - half_height, center[2]),  # Bottom-left
        (center[0] + half_width - skew_offset, center[1] - half_height, center[2]),  # Bottom-right
        (center[0] + half_width + skew_offset, center[1] + half_height, center[2]),  # Top-right
        (center[0] - half_width + skew_offset, center[1] + half_height, center[2])   # Top-left
    ]
    
    return points

# ============================================================================
# TRIANGLES
# ============================================================================

def create_triangle(
    p1: Point,
    p2: Point,
    p3: Point,
    corner_radius: float = 0.0,
    corner_segments: int = 3
) -> PointList:
    """
    Create a triangle from three points.
    Can optionally round the corners.
    """
    if corner_radius <= 0:
        return [p1, p2, p3]
    
    # For rounded triangles, we'd need to calculate corner positions
    # This is a simplified version - full implementation would be more complex
    return [p1, p2, p3]

def create_triangle_equilateral(
    center: Point = (0, 0, 0),
    size: float = 1.0,
    rotation: float = 0.0
) -> PointList:
    """Create an equilateral triangle."""
    # Calculate vertices of equilateral triangle
    height = size * math.sqrt(3) / 2
    
    points = [
        (0, height * 2/3, 0),           # Top vertex
        (-size/2, -height * 1/3, 0),   # Bottom-left
        (size/2, -height * 1/3, 0)     # Bottom-right
    ]
    
    # Apply rotation if needed
    if rotation != 0:
        cos_r = math.cos(rotation)
        sin_r = math.sin(rotation)
        rotated_points = []
        
        for x, y, z in points:
            x_rot = x * cos_r - y * sin_r
            y_rot = x * sin_r + y * cos_r
            rotated_points.append((x_rot, y_rot, z))
        
        points = rotated_points
    
    # Translate to center
    final_points = []
    for x, y, z in points:
        final_points.append((center[0] + x, center[1] + y, center[2] + z))
    
    return final_points

def create_triangle_right(
    center: Point = (0, 0, 0),
    width: float = 1.0,
    height: float = 1.0,
    right_angle_corner: str = 'bottom_left'  # 'bottom_left', 'bottom_right', 'top_left', 'top_right'
) -> PointList:
    """Create a right triangle with the right angle at specified corner."""
    half_width = width / 2
    half_height = height / 2
    
    if right_angle_corner == 'bottom_left':
        points = [
            (center[0] - half_width, center[1] - half_height, center[2]),  # Right angle corner
            (center[0] + half_width, center[1] - half_height, center[2]),  # Bottom-right
            (center[0] - half_width, center[1] + half_height, center[2])   # Top-left
        ]
    elif right_angle_corner == 'bottom_right':
        points = [
            (center[0] + half_width, center[1] - half_height, center[2]),  # Right angle corner
            (center[0] - half_width, center[1] - half_height, center[2]),  # Bottom-left
            (center[0] + half_width, center[1] + half_height, center[2])   # Top-right
        ]
    elif right_angle_corner == 'top_left':
        points = [
            (center[0] - half_width, center[1] + half_height, center[2]),  # Right angle corner
            (center[0] - half_width, center[1] - half_height, center[2]),  # Bottom-left
            (center[0] + half_width, center[1] + half_height, center[2])   # Top-right
        ]
    else:  # top_right
        points = [
            (center[0] + half_width, center[1] + half_height, center[2]),  # Right angle corner
            (center[0] + half_width, center[1] - half_height, center[2]),  # Bottom-right
            (center[0] - half_width, center[1] + half_height, center[2])   # Top-left
        ]
    
    return points

def create_triangle_isosceles(
    center: Point = (0, 0, 0),
    base_width: float = 1.0,
    height: float = 1.0,
    apex_direction: str = 'up'  # 'up', 'down', 'left', 'right'
) -> PointList:
    """Create an isosceles triangle (two equal sides)."""
    half_base = base_width / 2
    half_height = height / 2
    
    if apex_direction == 'up':
        points = [
            (center[0], center[1] + half_height, center[2]),           # Apex (top)
            (center[0] - half_base, center[1] - half_height, center[2]),  # Base left
            (center[0] + half_base, center[1] - half_height, center[2])   # Base right
        ]
    elif apex_direction == 'down':
        points = [
            (center[0], center[1] - half_height, center[2]),           # Apex (bottom)
            (center[0] - half_base, center[1] + half_height, center[2]),  # Base left
            (center[0] + half_base, center[1] + half_height, center[2])   # Base right
        ]
    elif apex_direction == 'left':
        points = [
            (center[0] - half_height, center[1], center[2]),           # Apex (left)
            (center[0] + half_height, center[1] - half_base, center[2]),  # Base bottom
            (center[0] + half_height, center[1] + half_base, center[2])   # Base top
        ]
    else:  # right
        points = [
            (center[0] + half_height, center[1], center[2]),           # Apex (right)
            (center[0] - half_height, center[1] - half_base, center[2]),  # Base bottom
            (center[0] - half_height, center[1] + half_base, center[2])   # Base top
        ]
    
    return points

# ============================================================================
# LINES AND CURVES
# ============================================================================

def create_line(
    start: Point,
    end: Point,
    segments: int = 1
) -> PointList:
    """Create a straight line between two points."""
    if segments <= 1:
        return [start, end]
    
    points = []
    for i in range(segments + 1):
        t = i / segments
        x = start[0] + (end[0] - start[0]) * t
        y = start[1] + (end[1] - start[1]) * t
        z = start[2] + (end[2] - start[2]) * t
        points.append((x, y, z))
    
    return points

def create_arc(
    center: Point = (0, 0, 0),
    radius: float = 1.0,
    start_angle: float = 0.0,
    end_angle: float = math.pi,
    segments: int = 16
) -> PointList:
    """Create a circular arc."""
    return create_circle(center, radius, segments, start_angle, end_angle)

def create_bezier_curve(
    start: Point,
    control1: Point,
    control2: Point,
    end: Point,
    segments: int = 20
) -> PointList:
    """Create a cubic Bezier curve."""
    points = []
    
    for i in range(segments + 1):
        t = i / segments
        t2 = t * t
        t3 = t2 * t
        mt = 1 - t
        mt2 = mt * mt
        mt3 = mt2 * mt
        
        # Cubic Bezier formula
        x = mt3 * start[0] + 3 * mt2 * t * control1[0] + 3 * mt * t2 * control2[0] + t3 * end[0]
        y = mt3 * start[1] + 3 * mt2 * t * control1[1] + 3 * mt * t2 * control2[1] + t3 * end[1]
        z = mt3 * start[2] + 3 * mt2 * t * control1[2] + 3 * mt * t2 * control2[2] + t3 * end[2]
        
        points.append((x, y, z))
    
    return points

def create_s_curve(
    start: Point,
    end: Point,
    curve_strength: float = 0.5,
    segments: int = 20
) -> PointList:
    """Create an S-shaped curve between two points."""
    # Calculate control points for S-curve
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dz = end[2] - start[2]
    
    # Perpendicular offset for S-curve
    perp_x = -dy * curve_strength
    perp_y = dx * curve_strength
    
    mid_x = (start[0] + end[0]) / 2
    mid_y = (start[1] + end[1]) / 2
    mid_z = (start[2] + end[2]) / 2
    
    control1 = (mid_x + perp_x, mid_y + perp_y, mid_z)
    control2 = (mid_x - perp_x, mid_y - perp_y, mid_z)
    
    return create_bezier_curve(start, control1, control2, end, segments)

def create_wave(
    start: Point,
    end: Point,
    frequency: float = 2.0,
    amplitude: float = 0.2,
    segments: int = 40
) -> PointList:
    """Create a sinusoidal wave between two points."""
    points = []
    
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dz = end[2] - start[2]
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    
    if length == 0:
        return [start, end]
    
    # Unit vector along the line
    unit_x = dx / length
    unit_y = dy / length
    unit_z = dz / length
    
    # Perpendicular vector for wave oscillation
    perp_x = -unit_y
    perp_y = unit_x
    
    for i in range(segments + 1):
        t = i / segments
        
        # Position along the line
        pos_x = start[0] + dx * t
        pos_y = start[1] + dy * t
        pos_z = start[2] + dz * t
        
        # Wave offset
        wave_offset = math.sin(t * frequency * 2 * math.pi) * amplitude
        
        # Apply wave offset perpendicular to line direction
        final_x = pos_x + perp_x * wave_offset
        final_y = pos_y + perp_y * wave_offset
        final_z = pos_z
        
        points.append((final_x, final_y, final_z))
    
    return points

def create_zigzag(
    start: Point,
    end: Point,
    frequency: float = 4.0,
    amplitude: float = 0.2,
    segments: int = 40
) -> PointList:
    """Create a zigzag pattern between two points."""
    points = []
    
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dz = end[2] - start[2]
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    
    if length == 0:
        return [start, end]
    
    # Unit vector along the line
    unit_x = dx / length
    unit_y = dy / length
    unit_z = dz / length
    
    # Perpendicular vector for zigzag oscillation
    perp_x = -unit_y
    perp_y = unit_x
    
    for i in range(segments + 1):
        t = i / segments
        
        # Position along the line
        pos_x = start[0] + dx * t
        pos_y = start[1] + dy * t
        pos_z = start[2] + dz * t
        
        # Zigzag offset (triangular wave)
        phase = (t * frequency) % 1.0
        if phase < 0.5:
            zigzag_offset = (phase * 4.0 - 1.0) * amplitude
        else:
            zigzag_offset = (3.0 - phase * 4.0) * amplitude
        
        # Apply zigzag offset perpendicular to line direction
        final_x = pos_x + perp_x * zigzag_offset
        final_y = pos_y + perp_y * zigzag_offset
        final_z = pos_z
        
        points.append((final_x, final_y, final_z))
    
    return points

# ============================================================================
# SPECIAL SHAPES
# ============================================================================

def create_spiral(
    center: Point = (0, 0, 0),
    start_radius: float = 0.1,
    end_radius: float = 2.0,
    turns: float = 3.0,
    segments: int = 100
) -> PointList:
    """Create a spiral shape."""
    points = []
    
    for i in range(segments + 1):
        t = i / segments
        
        # Interpolate radius
        radius = start_radius + (end_radius - start_radius) * t
        
        # Calculate angle (multiple turns)
        angle = t * turns * 2 * math.pi
        
        x = center[0] + radius * math.cos(angle)
        y = center[1] + radius * math.sin(angle)
        z = center[2]
        
        points.append((x, y, z))
    
    return points

def create_star(
    center: Point = (0, 0, 0),
    outer_radius: float = 1.0,
    inner_radius: float = 0.5,
    points: int = 5,
    rotation: float = 0.0
) -> PointList:
    """Create a star shape."""
    star_points = []
    total_points = points * 2  # Alternating outer and inner points
    
    for i in range(total_points):
        angle = (i / total_points) * 2 * math.pi + rotation
        
        # Alternate between outer and inner radius
        if i % 2 == 0:
            radius = outer_radius  # Outer point
        else:
            radius = inner_radius  # Inner point
        
        x = center[0] + radius * math.cos(angle)
        y = center[1] + radius * math.sin(angle)
        z = center[2]
        
        star_points.append((x, y, z))
    
    return star_points

def create_heart(
    center: Point = (0, 0, 0),
    size: float = 1.0,
    segments: int = 40
) -> PointList:
    """Create a heart shape."""
    points = []
    
    for i in range(segments + 1):
        t = (i / segments) * 2 * math.pi
        
        # Parametric heart equation
        x = 16 * math.sin(t)**3
        y = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
        
        # Scale and position
        x = center[0] + x * size * 0.05  # Scale factor to normalize size
        y = center[1] + y * size * 0.05
        z = center[2]
        
        points.append((x, y, z))
    
    return points