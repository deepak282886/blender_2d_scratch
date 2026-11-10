"""
facial_features.py - Comprehensive Facial Feature Library

Creates all types of cartoon facial features: eyes, mouths, noses, eyebrows.
Each feature supports multiple styles and expression states.
"""

import math
from typing import List, Tuple, Optional, Dict, Any, Union
from point_utils import Point, PointList, create_point, translate_points, scale_points, rotate_points_2d
from base_shapes import (
    create_circle, create_ellipse, create_rectangle, create_triangle_isosceles,
    create_line, create_arc, create_bezier_curve, create_heart, create_star
)
from shape_modifiers import (
    apply_squash_stretch, apply_corner_rounding, apply_sketchy_style,
    apply_clean_vector_style
)

# Type aliases
ExpressionType = str  # 'neutral', 'happy', 'sad', 'angry', 'surprised', 'sleepy', etc.
StyleType = str      # 'cartoon', 'anime', 'realistic', 'geometric', 'chibi', etc.
SizeType = str       # 'tiny', 'small', 'normal', 'large', 'huge'

# ============================================================================
# EYE COMPONENTS
# ============================================================================

def create_eye_basic_circle(
    center: Point = (0, 0, 0),
    size: float = 0.3,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """
    Create basic circular eye with pupil and iris.
    Returns dict with 'outline', 'iris', 'pupil', 'highlight' components.
    """
    components = {}
    
    # Eye outline (sclera)
    if expression == 'sleepy':
        # Half-closed eye
        outline_points = create_arc(center, size, 0, math.pi, segments=12)
    elif expression == 'surprised':
        # Wide open eye
        outline_points = create_circle(center, size * 1.3, segments=16)
    else:
        # Normal circular eye
        outline_points = create_circle(center, size, segments=16)
    
    components['outline'] = outline_points
    
    # Iris (colored part)
    iris_size = size * 0.7
    if expression == 'surprised':
        iris_size = size * 0.5  # Smaller iris when surprised
    
    iris_center = center
    if expression == 'angry':
        # Iris positioned lower for angry look
        iris_center = (center[0], center[1] - size * 0.1, center[2])
    
    components['iris'] = create_circle(iris_center, iris_size, segments=12)
    
    # Pupil (black center)
    pupil_size = iris_size * 0.4
    components['pupil'] = create_circle(iris_center, pupil_size, segments=8)
    
    # Highlight (small white dot)
    highlight_offset = pupil_size * 0.3
    highlight_center = (
        iris_center[0] + highlight_offset,
        iris_center[1] + highlight_offset,
        iris_center[2]
    )
    components['highlight'] = create_circle(highlight_center, pupil_size * 0.3, segments=6)
    
    return components

def create_eye_oval(
    center: Point = (0, 0, 0),
    width: float = 0.4,
    height: float = 0.3,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create oval-shaped eye (more realistic proportions)."""
    components = {}
    
    # Adjust dimensions based on expression
    if expression == 'sleepy':
        height *= 0.3  # Very flat
    elif expression == 'surprised':
        height *= 1.5  # Taller
        width *= 1.2   # Wider
    
    # Eye outline
    components['outline'] = create_ellipse(center, width * 2, height * 2, segments=16)
    
    # Iris and pupil
    iris_width = width * 0.8
    iris_height = height * 0.8
    components['iris'] = create_ellipse(center, iris_width * 2, iris_height * 2, segments=12)
    
    pupil_size = min(iris_width, iris_height) * 0.5
    components['pupil'] = create_circle(center, pupil_size, segments=8)
    
    # Highlight
    highlight_center = (center[0] + pupil_size * 0.3, center[1] + pupil_size * 0.3, center[2])
    components['highlight'] = create_circle(highlight_center, pupil_size * 0.4, segments=6)
    
    return components

def create_eye_almond(
    center: Point = (0, 0, 0),
    size: float = 0.35,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'anime'
) -> Dict[str, PointList]:
    """Create almond-shaped eye (anime/manga style)."""
    components = {}
    
    # Create almond shape using modified ellipse
    width = size * 2.5
    height = size * 1.2
    
    if expression == 'angry':
        # Slanted for angry look
        outline_points = create_ellipse(center, width, height, segments=16, rotation=math.pi/8)
    elif expression == 'happy':
        # Curved upward
        height *= 0.8
        outline_points = create_ellipse(center, width, height, segments=16)
    else:
        outline_points = create_ellipse(center, width, height, segments=16)
    
    components['outline'] = outline_points
    
    # Large anime iris
    iris_size = size * 0.9
    components['iris'] = create_circle(center, iris_size, segments=12)
    
    # Small pupil
    pupil_size = iris_size * 0.3
    components['pupil'] = create_circle(center, pupil_size, segments=8)
    
    # Multiple highlights (anime style)
    highlight1_center = (center[0] + iris_size * 0.3, center[1] + iris_size * 0.3, center[2])
    highlight2_center = (center[0] - iris_size * 0.2, center[1] + iris_size * 0.4, center[2])
    
    components['highlight'] = create_circle(highlight1_center, pupil_size * 0.6, segments=6)
    components['highlight2'] = create_circle(highlight2_center, pupil_size * 0.3, segments=6)
    
    return components

def create_eye_dot(
    center: Point = (0, 0, 0),
    size: float = 0.1,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'simple'
) -> Dict[str, PointList]:
    """Create simple dot eye (minimal cartoon style)."""
    components = {}
    
    if expression == 'sleepy':
        # Line instead of dot
        components['outline'] = create_line(
            (center[0] - size, center[1], center[2]),
            (center[0] + size, center[1], center[2])
        )
    elif expression == 'surprised':
        # Larger dot
        components['outline'] = create_circle(center, size * 1.5, segments=8)
    else:
        # Simple dot
        components['outline'] = create_circle(center, size, segments=8)
    
    return components

def create_eye_rectangular(
    center: Point = (0, 0, 0),
    width: float = 0.4,
    height: float = 0.25,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'geometric'
) -> Dict[str, PointList]:
    """Create rectangular/geometric eye."""
    components = {}
    
    if expression == 'sleepy':
        height *= 0.3
    elif expression == 'surprised':
        height *= 1.5
        width *= 1.2
    
    # Rectangular outline with rounded corners
    components['outline'] = create_rectangle(center, width, height, corner_radius=height*0.1)
    
    # Square iris
    iris_size = min(width, height) * 0.6
    components['iris'] = create_rectangle(center, iris_size, iris_size, corner_radius=iris_size*0.1)
    
    # Square pupil
    pupil_size = iris_size * 0.5
    components['pupil'] = create_rectangle(center, pupil_size, pupil_size)
    
    return components

def create_eye_star(
    center: Point = (0, 0, 0),
    size: float = 0.3,
    expression: ExpressionType = 'happy',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create star-shaped eye (for extreme emotions)."""
    components = {}
    
    # Star outline
    components['outline'] = create_star(center, size, size * 0.4, 5)
    
    # Smaller star pupil
    components['pupil'] = create_star(center, size * 0.3, size * 0.15, 5)
    
    return components

def create_eye_heart(
    center: Point = (0, 0, 0),
    size: float = 0.25,
    expression: ExpressionType = 'love',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create heart-shaped eye (for love/infatuation)."""
    components = {}
    
    # Heart outline
    components['outline'] = create_heart(center, size)
    
    # Small circular highlight
    highlight_center = (center[0] + size * 0.2, center[1] + size * 0.2, center[2])
    components['highlight'] = create_circle(highlight_center, size * 0.15, segments=6)
    
    return components

# ============================================================================
# MOUTH COMPONENTS
# ============================================================================

def create_mouth_line(
    center: Point = (0, 0, 0),
    width: float = 0.4,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'simple'
) -> Dict[str, PointList]:
    """Create simple line mouth."""
    components = {}
    
    half_width = width / 2
    
    if expression == 'happy':
        # Curved upward smile
        control_height = width * 0.2
        start = (center[0] - half_width, center[1], center[2])
        control1 = (center[0] - half_width/2, center[1] + control_height, center[2])
        control2 = (center[0] + half_width/2, center[1] + control_height, center[2])
        end = (center[0] + half_width, center[1], center[2])
        components['outline'] = create_bezier_curve(start, control1, control2, end, segments=12)
    
    elif expression == 'sad':
        # Curved downward frown
        control_height = width * 0.15
        start = (center[0] - half_width, center[1], center[2])
        control1 = (center[0] - half_width/2, center[1] - control_height, center[2])
        control2 = (center[0] + half_width/2, center[1] - control_height, center[2])
        end = (center[0] + half_width, center[1], center[2])
        components['outline'] = create_bezier_curve(start, control1, control2, end, segments=12)
    
    elif expression == 'angry':
        # Angular zigzag
        points = [
            (center[0] - half_width, center[1], center[2]),
            (center[0] - half_width/3, center[1] - width*0.1, center[2]),
            (center[0], center[1], center[2]),
            (center[0] + half_width/3, center[1] - width*0.1, center[2]),
            (center[0] + half_width, center[1], center[2])
        ]
        components['outline'] = points
    
    else:  # neutral
        # Straight line
        start = (center[0] - half_width, center[1], center[2])
        end = (center[0] + half_width, center[1], center[2])
        components['outline'] = [start, end]
    
    return components

def create_mouth_oval(
    center: Point = (0, 0, 0),
    width: float = 0.3,
    height: float = 0.2,
    expression: ExpressionType = 'surprised',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create oval mouth (open mouth expressions)."""
    components = {}
    
    if expression == 'surprised':
        # Perfect circle for "O" shape
        size = min(width, height)
        components['outline'] = create_circle(center, size, segments=12)
    
    elif expression == 'shouting':
        # Large oval
        components['outline'] = create_ellipse(center, width * 2, height * 2, segments=16)
        
        # Optional teeth
        tooth_width = width * 0.1
        tooth_height = height * 0.3
        teeth_points = []
        for i in range(-2, 3):  # 5 teeth
            tooth_center = (center[0] + i * tooth_width * 1.2, center[1] + height * 0.6, center[2])
            tooth = create_rectangle(tooth_center, tooth_width, tooth_height)
            teeth_points.extend(tooth)
        components['teeth'] = teeth_points
    
    else:
        # Regular oval
        components['outline'] = create_ellipse(center, width * 2, height * 2, segments=12)
    
    return components

def create_mouth_smile(
    center: Point = (0, 0, 0),
    width: float = 0.5,
    curve_height: float = 0.15,
    expression: ExpressionType = 'happy',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create curved smile mouth."""
    components = {}
    
    half_width = width / 2
    
    if expression == 'happy':
        # Standard upward curve
        start = (center[0] - half_width, center[1], center[2])
        control = (center[0], center[1] + curve_height, center[2])
        end = (center[0] + half_width, center[1], center[2])
        
        # Create arc
        components['outline'] = create_arc(
            (center[0], center[1] - curve_height * 2, center[2]),
            width * 0.8,
            math.pi/6, math.pi - math.pi/6,
            segments=16
        )
    
    elif expression == 'grin':
        # Wide grin with teeth showing
        components['outline'] = create_ellipse(center, width * 2, curve_height * 2, segments=16)
        
        # Add teeth
        tooth_count = 6
        tooth_width = width / tooth_count * 0.8
        for i in range(tooth_count):
            tooth_x = center[0] - half_width + (i + 0.5) * width / tooth_count
            tooth_center = (tooth_x, center[1], center[2])
            tooth = create_rectangle(tooth_center, tooth_width, curve_height * 0.8)
            if i == 0:
                components['teeth'] = tooth
            else:
                components['teeth'].extend(tooth)
    
    return components

def create_mouth_frown(
    center: Point = (0, 0, 0),
    width: float = 0.4,
    curve_depth: float = 0.1,
    expression: ExpressionType = 'sad',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create downward frown mouth."""
    components = {}
    
    # Inverted arc for frown
    components['outline'] = create_arc(
        (center[0], center[1] + curve_depth * 3, center[2]),
        width * 0.8,
        math.pi + math.pi/6, 2*math.pi - math.pi/6,
        segments=12
    )
    
    return components

def create_mouth_wavy(
    center: Point = (0, 0, 0),
    width: float = 0.4,
    expression: ExpressionType = 'confused',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create wavy mouth (confusion, uncertainty)."""
    components = {}
    
    # Create wavy line
    from base_shapes import create_wave
    start = (center[0] - width/2, center[1], center[2])
    end = (center[0] + width/2, center[1], center[2])
    
    components['outline'] = create_wave(start, end, frequency=2.0, amplitude=width*0.1, segments=20)
    
    return components

# ============================================================================
# NOSE COMPONENTS
# ============================================================================

def create_nose_dot(
    center: Point = (0, 0, 0),
    size: float = 0.05,
    style: StyleType = 'simple'
) -> Dict[str, PointList]:
    """Create simple dot nose."""
    components = {}
    components['outline'] = create_circle(center, size, segments=6)
    return components

def create_nose_double_dot(
    center: Point = (0, 0, 0),
    size: float = 0.04,
    spacing: float = 0.08,
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create double dot nose (nostrils)."""
    components = {}
    
    left_nostril = (center[0] - spacing/2, center[1], center[2])
    right_nostril = (center[0] + spacing/2, center[1], center[2])
    
    left_points = create_circle(left_nostril, size, segments=6)
    right_points = create_circle(right_nostril, size, segments=6)
    
    components['outline'] = left_points + right_points
    
    return components

def create_nose_triangle(
    center: Point = (0, 0, 0),
    size: float = 0.1,
    direction: str = 'down',  # 'up', 'down', 'left', 'right'
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create triangular nose."""
    components = {}
    
    components['outline'] = create_triangle_isosceles(
        center, size, size * 0.8, apex_direction=direction
    )
    
    return components

def create_nose_line(
    center: Point = (0, 0, 0),
    length: float = 0.15,
    orientation: str = 'vertical',  # 'vertical', 'horizontal'
    style: StyleType = 'minimal'
) -> Dict[str, PointList]:
    """Create simple line nose."""
    components = {}
    
    if orientation == 'vertical':
        start = (center[0], center[1] - length/2, center[2])
        end = (center[0], center[1] + length/2, center[2])
    else:  # horizontal
        start = (center[0] - length/2, center[1], center[2])
        end = (center[0] + length/2, center[1], center[2])
    
    components['outline'] = [start, end]
    
    return components

def create_nose_l_shape(
    center: Point = (0, 0, 0),
    size: float = 0.12,
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create L-shaped nose profile."""
    components = {}
    
    points = [
        (center[0], center[1] + size/2, center[2]),        # Top
        (center[0], center[1], center[2]),                 # Corner
        (center[0] + size/2, center[1], center[2])         # Right
    ]
    
    components['outline'] = points
    
    return components

def create_nose_curved(
    center: Point = (0, 0, 0),
    size: float = 0.15,
    curve_direction: str = 'right',  # 'left', 'right'
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create curved nose (hook or button nose)."""
    components = {}
    
    if curve_direction == 'right':
        start = (center[0], center[1] + size/2, center[2])
        control = (center[0] + size/3, center[1], center[2])
        end = (center[0], center[1] - size/2, center[2])
    else:  # left
        start = (center[0], center[1] + size/2, center[2])
        control = (center[0] - size/3, center[1], center[2])
        end = (center[0], center[1] - size/2, center[2])
    
    # Simple curve using 3 points
    components['outline'] = [start, control, end]
    
    return components

# ============================================================================
# EYEBROW COMPONENTS
# ============================================================================

def create_eyebrow_line(
    center: Point = (0, 0, 0),
    width: float = 0.4,
    thickness: float = 0.02,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'simple'
) -> Dict[str, PointList]:
    """Create simple line eyebrow."""
    components = {}
    
    half_width = width / 2
    
    if expression == 'angry':
        # Angled downward toward center
        start = (center[0] - half_width, center[1] + thickness, center[2])
        end = (center[0] + half_width, center[1] - thickness, center[2])
    elif expression == 'surprised':
        # High arched
        start = (center[0] - half_width, center[1], center[2])
        mid = (center[0], center[1] + thickness * 3, center[2])
        end = (center[0] + half_width, center[1], center[2])
        components['outline'] = [start, mid, end]
        return components
    elif expression == 'sad':
        # Droopy outer ends
        start = (center[0] - half_width, center[1], center[2])
        end = (center[0] + half_width, center[1] - thickness, center[2])
    else:  # neutral
        # Straight line
        start = (center[0] - half_width, center[1], center[2])
        end = (center[0] + half_width, center[1], center[2])
    
    components['outline'] = [start, end]
    
    return components

def create_eyebrow_thick(
    center: Point = (0, 0, 0),
    width: float = 0.4,
    thickness: float = 0.06,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """Create thick rectangular eyebrow."""
    components = {}
    
    if expression == 'angry':
        # Angled thick brow
        rotation = -math.pi / 8  # Angled downward
        components['outline'] = create_rectangle(center, width, thickness, rotation=rotation)
    else:
        # Standard thick brow
        components['outline'] = create_rectangle(center, width, thickness, corner_radius=thickness/3)
    
    return components

def create_eyebrow_bushy(
    center: Point = (0, 0, 0),
    width: float = 0.45,
    expression: ExpressionType = 'neutral',
    style: StyleType = 'sketchy'
) -> Dict[str, PointList]:
    """Create bushy, hairy eyebrow."""
    components = {}
    
    # Create base rectangle
    base_brow = create_rectangle(center, width, 0.08, corner_radius=0.02)
    
    # Add sketchy texture
    sketchy_brow = apply_sketchy_style(base_brow, roughness=0.02)
    
    components['outline'] = sketchy_brow
    
    return components

# ============================================================================
# COMPLETE FACIAL FEATURE SETS
# ============================================================================

def create_eye_pair(
    center: Point = (0, 0, 0),
    eye_spacing: float = 0.8,
    eye_type: str = 'circle',
    expression: ExpressionType = 'neutral',
    style: StyleType = 'cartoon'
) -> Dict[str, Dict[str, PointList]]:
    """
    Create a pair of eyes with proper spacing.
    Returns dict with 'left_eye' and 'right_eye' components.
    """
    half_spacing = eye_spacing / 2
    left_center = (center[0] - half_spacing, center[1], center[2])
    right_center = (center[0] + half_spacing, center[1], center[2])
    
    # Choose eye creation function based on type
    eye_functions = {
        'circle': create_eye_basic_circle,
        'oval': create_eye_oval,
        'almond': create_eye_almond,
        'dot': create_eye_dot,
        'rectangular': create_eye_rectangular,
        'star': create_eye_star,
        'heart': create_eye_heart
    }
    
    eye_func = eye_functions.get(eye_type, create_eye_basic_circle)
    
    return {
        'left_eye': eye_func(left_center, expression=expression, style=style),
        'right_eye': eye_func(right_center, expression=expression, style=style)
    }

def create_eyebrow_pair(
    center: Point = (0, 0, 0),
    eye_spacing: float = 0.8,
    brow_offset: float = 0.15,  # Distance above eyes
    brow_type: str = 'line',
    expression: ExpressionType = 'neutral',
    style: StyleType = 'simple'
) -> Dict[str, Dict[str, PointList]]:
    """
    Create a pair of eyebrows positioned above eyes.
    """
    half_spacing = eye_spacing / 2
    left_center = (center[0] - half_spacing, center[1] + brow_offset, center[2])
    right_center = (center[0] + half_spacing, center[1] + brow_offset, center[2])
    
    brow_functions = {
        'line': create_eyebrow_line,
        'thick': create_eyebrow_thick,
        'bushy': create_eyebrow_bushy
    }
    
    brow_func = brow_functions.get(brow_type, create_eyebrow_line)
    
    return {
        'left_brow': brow_func(left_center, expression=expression, style=style),
        'right_brow': brow_func(right_center, expression=expression, style=style)
    }

def create_complete_face_features(
    center: Point = (0, 0, 0),
    eye_type: str = 'circle',
    mouth_type: str = 'line',
    nose_type: str = 'dot',
    brow_type: str = 'line',
    expression: ExpressionType = 'neutral',
    style: StyleType = 'cartoon',
    feature_scale: float = 1.0
) -> Dict[str, Any]:
    """
    Create complete set of facial features positioned relative to each other.
    Returns comprehensive dict with all facial components.
    """
    features = {}
    
    # Scale factors for different features
    eye_scale = feature_scale
    mouth_scale = feature_scale
    nose_scale = feature_scale * 0.8
    brow_scale = feature_scale
    
    # Positioning offsets
    eye_y_offset = 0.1 * feature_scale
    mouth_y_offset = -0.3 * feature_scale
    nose_y_offset = -0.1 * feature_scale
    brow_y_offset = 0.25 * feature_scale
    
    # Create eyes
    eye_center = (center[0], center[1] + eye_y_offset, center[2])
    features['eyes'] = create_eye_pair(
        eye_center, 0.8 * eye_scale, eye_type, expression, style
    )
    
    # Create eyebrows
    features['eyebrows'] = create_eyebrow_pair(
        eye_center, 0.8 * brow_scale, 0.15 * brow_scale, brow_type, expression, style
    )
    
    # Create mouth
    mouth_functions = {
        'line': create_mouth_line,
        'oval': create_mouth_oval,
        'smile': create_mouth_smile,
        'frown': create_mouth_frown,
        'wavy': create_mouth_wavy
    }
    
    mouth_func = mouth_functions.get(mouth_type, create_mouth_line)
    mouth_center = (center[0], center[1] + mouth_y_offset, center[2])
    features['mouth'] = mouth_func(mouth_center, expression=expression, style=style)
    
    # Create nose
    nose_functions = {
        'dot': create_nose_dot,
        'double_dot': create_nose_double_dot,
        'triangle': create_nose_triangle,
        'line': create_nose_line,
        'l_shape': create_nose_l_shape,
        'curved': create_nose_curved
    }
    
    nose_func = nose_functions.get(nose_type, create_nose_dot)
    nose_center = (center[0], center[1] + nose_y_offset, center[2])
    features['nose'] = nose_func(nose_center, style=style)
    
    return features

# ============================================================================
# EXPRESSION PRESETS
# ============================================================================

def get_expression_preset(expression: ExpressionType) -> Dict[str, Any]:
    """
    Get preset parameters for common expressions.
    Returns dict with feature types and modifications for the expression.
    """
    presets = {
        'happy': {
            'eye_type': 'circle',
            'mouth_type': 'smile',
            'nose_type': 'dot',
            'brow_type': 'line',
            'modifications': {
                'mouth_curve_height': 0.2,
                'eye_size_multiplier': 1.0,
                'brow_angle': 0.0
            }
        },
        
        'sad': {
            'eye_type': 'oval',
            'mouth_type': 'frown',
            'nose_type': 'dot',
            'brow_type': 'line',
            'modifications': {
                'mouth_curve_depth': 0.15,
                'eye_height_multiplier': 0.8,
                'brow_droop': 0.1
            }
        },
        
        'angry': {
            'eye_type': 'almond',
            'mouth_type': 'line',
            'nose_type': 'triangle',
            'brow_type': 'thick',
            'modifications': {
                'mouth_zigzag': True,
                'eye_slant': math.pi/8,
                'brow_angle': -math.pi/6
            }
        },
        
        'surprised': {
            'eye_type': 'circle',
            'mouth_type': 'oval',
            'nose_type': 'dot',
            'brow_type': 'line',
            'modifications': {
                'eye_size_multiplier': 1.4,
                'mouth_size_multiplier': 1.2,
                'brow_height_offset': 0.3
            }
        },
        
        'sleepy': {
            'eye_type': 'oval',
            'mouth_type': 'line',
            'nose_type': 'dot',
            'brow_type': 'line',
            'modifications': {
                'eye_height_multiplier': 0.3,
                'mouth_width_multiplier': 0.8,
                'brow_droop': 0.05
            }
        },
        
        'confused': {
            'eye_type': 'circle',
            'mouth_type': 'wavy',
            'nose_type': 'dot',
            'brow_type': 'line',
            'modifications': {
                'mouth_wave_frequency': 2.0,
                'eye_size_multiplier': 0.9,
                'brow_asymmetry': True
            }
        },
        
        'love': {
            'eye_type': 'heart',
            'mouth_type': 'smile',
            'nose_type': 'dot',
            'brow_type': 'line',
            'modifications': {
                'mouth_curve_height': 0.25,
                'eye_size_multiplier': 1.1
            }
        },
        
        'excited': {
            'eye_type': 'star',
            'mouth_type': 'smile',
            'nose_type': 'dot',
            'brow_type': 'line',
            'modifications': {
                'mouth_width_multiplier': 1.3,
                'eye_size_multiplier': 1.2,
                'show_teeth': True
            }
        }
    }
    
    return presets.get(expression, presets['happy'])  # Default to happy

# ============================================================================
# STYLE PRESETS
# ============================================================================

def get_style_preset(style: StyleType) -> Dict[str, Any]:
    """
    Get preset parameters for different art styles.
    Returns dict with style-specific modifications.
    """
    style_presets = {
        'cartoon': {
            'line_style': 'clean_vector',
            'feature_simplification': 'moderate',
            'proportions': 'exaggerated',
            'default_eye_type': 'circle',
            'default_mouth_type': 'line',
            'corner_rounding': 0.05
        },
        
        'anime': {
            'line_style': 'clean_vector',
            'feature_simplification': 'detailed',
            'proportions': 'stylized',
            'default_eye_type': 'almond',
            'default_mouth_type': 'line',
            'eye_size_multiplier': 1.5,
            'highlight_count': 2
        },
        
        'chibi': {
            'line_style': 'clean_vector',
            'feature_simplification': 'simple',
            'proportions': 'super_deformed',
            'default_eye_type': 'circle',
            'default_mouth_type': 'dot',
            'eye_size_multiplier': 2.0,
            'mouth_size_multiplier': 0.7,
            'nose_size_multiplier': 0.5
        },
        
        'realistic': {
            'line_style': 'smooth',
            'feature_simplification': 'detailed',
            'proportions': 'anatomical',
            'default_eye_type': 'oval',
            'default_mouth_type': 'curved',
            'default_nose_type': 'curved',
            'corner_rounding': 0.02
        },
        
        'geometric': {
            'line_style': 'angular',
            'feature_simplification': 'simple',
            'proportions': 'geometric',
            'default_eye_type': 'rectangular',
            'default_mouth_type': 'line',
            'default_nose_type': 'triangle',
            'corner_rounding': 0.0
        },
        
        'sketchy': {
            'line_style': 'rough',
            'feature_simplification': 'loose',
            'proportions': 'organic',
            'line_variation': 0.03,
            'multiple_strokes': True,
            'corner_rounding': 0.03
        },
        
        'rubber_hose': {
            'line_style': 'wobbly',
            'feature_simplification': 'minimal',
            'proportions': 'flexible',
            'default_eye_type': 'dot',
            'default_mouth_type': 'oval',
            'wobble_frequency': 2.0,
            'wobble_amplitude': 0.02
        }
    }
    
    return style_presets.get(style, style_presets['cartoon'])

# ============================================================================
# ADVANCED FEATURE COMBINATIONS
# ============================================================================

def create_character_face(
    center: Point = (0, 0, 0),
    character_type: str = 'human',
    age_group: str = 'adult',  # 'child', 'teen', 'adult', 'elderly'
    expression: ExpressionType = 'neutral',
    style: StyleType = 'cartoon',
    personality_traits: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Create complete character face with personality-based feature selection.
    
    Args:
        character_type: 'human', 'animal', 'robot', 'monster'
        age_group: Affects feature proportions and types
        personality_traits: ['friendly', 'mean', 'intelligent', 'silly', etc.]
    """
    if personality_traits is None:
        personality_traits = []
    
    # Age-based modifications
    age_modifications = {
        'child': {
            'eye_size_multiplier': 1.4,
            'mouth_size_multiplier': 0.8,
            'nose_size_multiplier': 0.6,
            'feature_spacing_multiplier': 0.9,
            'default_eye_type': 'circle'
        },
        'teen': {
            'eye_size_multiplier': 1.2,
            'mouth_size_multiplier': 0.9,
            'nose_size_multiplier': 0.8,
            'default_eye_type': 'almond'
        },
        'adult': {
            'eye_size_multiplier': 1.0,
            'mouth_size_multiplier': 1.0,
            'nose_size_multiplier': 1.0
        },
        'elderly': {
            'eye_size_multiplier': 0.9,
            'mouth_size_multiplier': 0.9,
            'nose_size_multiplier': 1.2,
            'additional_wrinkles': True,
            'brow_type': 'bushy'
        }
    }
    
    # Personality-based feature selection
    personality_features = {
        'friendly': {'eye_type': 'circle', 'mouth_type': 'smile', 'brow_type': 'line'},
        'mean': {'eye_type': 'almond', 'mouth_type': 'frown', 'brow_type': 'thick'},
        'intelligent': {'eye_type': 'oval', 'nose_type': 'curved', 'brow_type': 'thick'},
        'silly': {'eye_type': 'circle', 'mouth_type': 'wavy', 'nose_type': 'dot'},
        'mysterious': {'eye_type': 'almond', 'mouth_type': 'line', 'nose_type': 'triangle'},
        'innocent': {'eye_type': 'circle', 'mouth_type': 'small_smile', 'nose_type': 'dot'}
    }
    
    # Start with base features
    base_features = get_expression_preset(expression)
    age_mods = age_modifications.get(age_group, {})
    style_mods = get_style_preset(style)
    
    # Apply personality traits
    for trait in personality_traits:
        if trait in personality_features:
            trait_features = personality_features[trait]
            base_features.update(trait_features)
    
    # Create the face with all modifications
    face_features = create_complete_face_features(
        center=center,
        eye_type=base_features.get('eye_type', 'circle'),
        mouth_type=base_features.get('mouth_type', 'line'),
        nose_type=base_features.get('nose_type', 'dot'),
        brow_type=base_features.get('brow_type', 'line'),
        expression=expression,
        style=style,
        feature_scale=age_mods.get('feature_spacing_multiplier', 1.0)
    )
    
    # Store metadata for reference
    face_features['metadata'] = {
        'character_type': character_type,
        'age_group': age_group,
        'expression': expression,
        'style': style,
        'personality_traits': personality_traits,
        'applied_modifications': {**base_features, **age_mods, **style_mods}
    }
    
    return face_features

def animate_facial_expression_transition(
    base_features: Dict[str, Any],
    target_expression: ExpressionType,
    frame_count: int = 12,
    easing: str = 'ease_in_out'
) -> List[Dict[str, Any]]:
    """
    Create animation frames transitioning between facial expressions.
    Returns list of feature dicts for each frame.
    """
    frames = []
    target_preset = get_expression_preset(target_expression)
    
    for frame in range(frame_count):
        t = frame / (frame_count - 1) if frame_count > 1 else 0
        
        # Apply easing
        if easing == 'ease_in_out':
            t = t * t * (3.0 - 2.0 * t)  # Smoothstep
        elif easing == 'ease_in':
            t = t * t
        elif easing == 'ease_out':
            t = 1.0 - (1.0 - t) * (1.0 - t)
        
        # Interpolate between base and target features
        frame_features = interpolate_expression_features(base_features, target_preset, t)
        frames.append(frame_features)
    
    return frames

def interpolate_expression_features(
    base_features: Dict[str, Any],
    target_features: Dict[str, Any],
    t: float
) -> Dict[str, Any]:
    """
    Interpolate between two sets of facial features.
    t=0 returns base_features, t=1 returns target_features.
    """
    # This is a simplified version - full implementation would interpolate
    # all numeric parameters and handle feature type transitions
    
    interpolated = base_features.copy()
    
    # Interpolate numeric values
    for key, target_value in target_features.get('modifications', {}).items():
        if isinstance(target_value, (int, float)):
            base_value = base_features.get('modifications', {}).get(key, 0)
            interpolated_value = base_value + (target_value - base_value) * t
            if 'modifications' not in interpolated:
                interpolated['modifications'] = {}
            interpolated['modifications'][key] = interpolated_value
    
    # Handle feature type transitions (simplified - could be more sophisticated)
    if t > 0.5:  # Switch to target features halfway through
        for key in ['eye_type', 'mouth_type', 'nose_type', 'brow_type']:
            if key in target_features:
                interpolated[key] = target_features[key]
    
    return interpolated

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_feature_bounds(features: Dict[str, Any]) -> Tuple[Point, Point]:
    """
    Calculate bounding box of all facial features.
    Returns (min_point, max_point).
    """
    all_points = []
    
    def collect_points_from_dict(feature_dict):
        if isinstance(feature_dict, dict):
            for value in feature_dict.values():
                if isinstance(value, list) and value and isinstance(value[0], tuple):
                    # This is a point list
                    all_points.extend(value)
                elif isinstance(value, dict):
                    # Recursive dict
                    collect_points_from_dict(value)
    
    collect_points_from_dict(features)
    
    if not all_points:
        return ((0, 0, 0), (0, 0, 0))
    
    from point_utils import calculate_bounding_box
    return calculate_bounding_box(all_points)

def scale_facial_features(
    features: Dict[str, Any],
    scale_factor: float,
    center: Optional[Point] = None
) -> Dict[str, Any]:
    """
    Scale all facial features uniformly.
    """
    if center is None:
        min_point, max_point = get_feature_bounds(features)
        center = (
            (min_point[0] + max_point[0]) / 2,
            (min_point[1] + max_point[1]) / 2,
            (min_point[2] + max_point[2]) / 2
        )
    
    def scale_points_in_dict(feature_dict):
        scaled_dict = {}
        for key, value in feature_dict.items():
            if isinstance(value, list) and value and isinstance(value[0], tuple):
                # This is a point list - scale it
                scaled_dict[key] = scale_points(value, scale_factor, center)
            elif isinstance(value, dict):
                # Recursive dict
                scaled_dict[key] = scale_points_in_dict(value)
            else:
                # Other data (metadata, etc.)
                scaled_dict[key] = value
        return scaled_dict
    
    return scale_points_in_dict(features)