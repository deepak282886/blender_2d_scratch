"""
head_shapes.py - Comprehensive Head and Skull Shape Library

Creates all types of cartoon head shapes and skull forms.
These serve as the foundation for placing facial features.
"""

import math
from typing import List, Tuple, Optional, Dict, Any, Union
from point_utils import Point, PointList, create_point, translate_points, scale_points, rotate_points_2d
from base_shapes import (
    create_circle, create_ellipse, create_rectangle, create_triangle_isosceles,
    create_egg_shape, create_heart, create_trapezoid
)
from shape_modifiers import (
    apply_squash_stretch, apply_corner_rounding, apply_taper,
    apply_sketchy_style, apply_clean_vector_style, apply_bend
)

# Type aliases
HeadType = str     # 'circle', 'oval', 'square', 'heart', etc.
ProportionType = str  # 'realistic', 'cartoon', 'chibi', 'heroic'
AgeGroup = str     # 'baby', 'child', 'teen', 'adult', 'elderly'

# ============================================================================
# BASIC HEAD SHAPES
# ============================================================================

def create_head_circle(
    center: Point = (0, 0, 0),
    radius: float = 1.0,
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create perfectly circular head.
    Classic cartoon style, especially good for simple characters.
    """
    components = {}
    
    # Age-based radius adjustments
    age_multipliers = {
        'baby': 1.2,    # Bigger head relative to body
        'child': 1.1,
        'teen': 1.0,
        'adult': 1.0,
        'elderly': 0.95
    }
    
    adjusted_radius = radius * age_multipliers.get(age_group, 1.0)
    
    # Proportion-based segment count
    segments = {
        'realistic': 32,
        'cartoon': 24,
        'chibi': 16,
        'heroic': 28
    }.get(proportion_style, 24)
    
    components['outline'] = create_circle(center, adjusted_radius, segments)
    
    # Optional chin definition for more realistic styles
    if proportion_style in ['realistic', 'heroic']:
        # Add subtle chin point
        chin_center = (center[0], center[1] - adjusted_radius * 0.8, center[2])
        chin_points = create_circle(chin_center, adjusted_radius * 0.2, 8)
        components['chin_detail'] = chin_points
    
    return components

def create_head_oval_vertical(
    center: Point = (0, 0, 0),
    width: float = 1.6,
    height: float = 2.0,
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create vertically oriented oval head (taller than wide).
    Good for elongated character designs.
    """
    components = {}
    
    # Age adjustments
    age_adjustments = {
        'baby': {'width_mult': 1.1, 'height_mult': 0.9},    # Rounder
        'child': {'width_mult': 1.05, 'height_mult': 0.95},
        'teen': {'width_mult': 1.0, 'height_mult': 1.0},
        'adult': {'width_mult': 1.0, 'height_mult': 1.0},
        'elderly': {'width_mult': 0.95, 'height_mult': 1.05}  # Slightly narrower
    }
    
    adj = age_adjustments.get(age_group, {'width_mult': 1.0, 'height_mult': 1.0})
    final_width = width * adj['width_mult']
    final_height = height * adj['height_mult']
    
    segments = {
        'realistic': 32,
        'cartoon': 20,
        'chibi': 16,
        'heroic': 24
    }.get(proportion_style, 20)
    
    components['outline'] = create_ellipse(center, final_width, final_height, segments)
    
    return components

def create_head_oval_horizontal(
    center: Point = (0, 0, 0),
    width: float = 2.0,
    height: float = 1.4,
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create horizontally oriented oval head (wider than tall).
    Good for stocky or chubby character designs.
    """
    components = {}
    
    # Age and proportion adjustments
    if age_group == 'baby':
        width *= 1.15
        height *= 1.1
    elif age_group == 'elderly':
        height *= 0.95  # Slightly flatter
    
    segments = {
        'realistic': 28,
        'cartoon': 18,
        'chibi': 14,
        'heroic': 22
    }.get(proportion_style, 18)
    
    components['outline'] = create_ellipse(center, width, height, segments)
    
    return components

def create_head_square(
    center: Point = (0, 0, 0),
    size: float = 1.8,
    corner_radius: float = 0.2,
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create square/rectangular head with rounded corners.
    Good for blocky, strong, or robotic characters.
    """
    components = {}
    
    # Age-based size and corner adjustments
    age_adjustments = {
        'baby': {'size_mult': 1.1, 'corner_mult': 1.5},     # Rounder corners
        'child': {'size_mult': 1.05, 'corner_mult': 1.2},
        'teen': {'size_mult': 1.0, 'corner_mult': 1.0},
        'adult': {'size_mult': 1.0, 'corner_mult': 1.0},
        'elderly': {'size_mult': 0.95, 'corner_mult': 0.8}   # Sharper corners
    }
    
    adj = age_adjustments.get(age_group, {'size_mult': 1.0, 'corner_mult': 1.0})
    final_size = size * adj['size_mult']
    final_corner_radius = corner_radius * adj['corner_mult']
    
    # Proportion-based corner segments
    corner_segments = {
        'realistic': 6,
        'cartoon': 4,
        'chibi': 3,
        'heroic': 5
    }.get(proportion_style, 4)
    
    components['outline'] = create_rectangle(
        center, final_size, final_size, final_corner_radius, corner_segments
    )
    
    return components

def create_head_heart(
    center: Point = (0, 0, 0),
    size: float = 1.5,
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create heart-shaped head (wide forehead, pointed chin).
    Good for feminine or delicate character designs.
    """
    components = {}
    
    # Age adjustments for heart shape
    if age_group in ['baby', 'child']:
        # Less pronounced point for younger characters
        size *= 1.1
    elif age_group == 'elderly':
        size *= 0.9
    
    # Create heart shape using modified approach
    # Heart shape is complex, so we'll approximate with curves
    points = []
    segments = 32
    
    for i in range(segments):
        t = (i / segments) * 2 * math.pi
        
        # Parametric heart equations (modified for head shape)
        x = 16 * math.sin(t)**3
        y = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
        
        # Scale and position
        scale_factor = size * 0.04  # Normalize the parametric equations
        final_x = center[0] + x * scale_factor
        final_y = center[1] + y * scale_factor
        
        points.append((final_x, final_y, center[2]))
    
    components['outline'] = points
    
    return components

def create_head_diamond(
    center: Point = (0, 0, 0),
    width: float = 1.4,
    height: float = 1.8,
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create diamond-shaped head (wide middle, narrow top and bottom).
    Good for alien or unusual character designs.
    """
    components = {}
    
    # Age adjustments
    if age_group in ['baby', 'child']:
        # Less angular for younger characters
        corner_radius = width * 0.1
    else:
        corner_radius = width * 0.05
    
    # Create diamond as rotated square
    diamond_points = create_rectangle(center, width, height, corner_radius)
    
    # Rotate 45 degrees to make diamond
    components['outline'] = rotate_points_2d(diamond_points, math.pi/4, center)
    
    return components

def create_head_pear(
    center: Point = (0, 0, 0),
    width: float = 1.6,
    height: float = 1.9,
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create pear-shaped head (narrow forehead, wide jaw).
    Good for heavy-set or masculine characters.
    """
    components = {}
    
    # Create pear shape using taper modifier on oval
    base_oval = create_ellipse(center, width, height, 24)
    
    # Taper the top to make it narrower
    taper_factor = 0.7 if age_group in ['baby', 'child'] else 0.6
    components['outline'] = apply_taper(
        base_oval, 
        taper_factor, 
        taper_axis='y', 
        taper_direction='top'
    )
    
    return components

def create_head_triangular(
    center: Point = (0, 0, 0),
    base_width: float = 1.8,
    height: float = 2.0,
    point_direction: str = 'up',  # 'up', 'down'
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create triangular head shape.
    Point up = narrow chin, Point down = narrow forehead.
    """
    components = {}
    
    # Age-based corner rounding
    corner_radius = {
        'baby': base_width * 0.15,
        'child': base_width * 0.12,
        'teen': base_width * 0.08,
        'adult': base_width * 0.05,
        'elderly': base_width * 0.03
    }.get(age_group, base_width * 0.05)
    
    if point_direction == 'up':
        # Narrow top (pointed chin up)
        components['outline'] = create_triangle_isosceles(
            center, base_width, height, apex_direction='up'
        )
    else:
        # Narrow bottom (pointed forehead down)
        components['outline'] = create_triangle_isosceles(
            center, base_width, height, apex_direction='down'
        )
    
    # Apply corner rounding for softer look
    if corner_radius > 0:
        components['outline'] = apply_corner_rounding(
            components['outline'], corner_radius
        )
    
    return components

# ============================================================================
# SPECIALIZED HEAD SHAPES
# ============================================================================

def create_head_egg(
    center: Point = (0, 0, 0),
    width: float = 1.4,
    height: float = 1.8,
    pointedness: float = 0.3,
    point_direction: str = 'up',  # 'up', 'down'
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create egg-shaped head (oval with one pointed end).
    Very common in cartoon character design.
    """
    components = {}
    
    # Age-based pointedness adjustment
    age_pointedness = {
        'baby': pointedness * 0.5,      # Much rounder
        'child': pointedness * 0.7,
        'teen': pointedness * 0.9,
        'adult': pointedness,
        'elderly': pointedness * 1.1    # Slightly more pointed
    }.get(age_group, pointedness)
    
    segments = {
        'realistic': 32,
        'cartoon': 24,
        'chibi': 16,
        'heroic': 28
    }.get(proportion_style, 24)
    
    components['outline'] = create_egg_shape(
        center, width, height, age_pointedness, segments, point_direction == 'up'
    )
    
    return components

def create_head_skull(
    center: Point = (0, 0, 0),
    size: float = 1.5,
    jaw_width: float = 1.2,
    forehead_height: float = 0.8,
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create anatomically-inspired skull shape.
    Separate cranium and jaw areas.
    """
    components = {}
    
    # Create cranium (upper part)
    cranium_center = (center[0], center[1] + forehead_height/2, center[2])
    cranium_width = size
    cranium_height = size * 0.8
    
    components['cranium'] = create_ellipse(
        cranium_center, cranium_width, cranium_height, 20
    )
    
    # Create jaw (lower part)
    jaw_center = (center[0], center[1] - forehead_height/2, center[2])
    jaw_height = size * 0.6
    
    # Age-based jaw adjustments
    if age_group in ['baby', 'child']:
        jaw_width *= 0.8  # Smaller jaw for young characters
        jaw_height *= 0.8
    elif age_group == 'elderly':
        jaw_height *= 0.9  # Slightly smaller jaw
    
    components['jaw'] = create_ellipse(jaw_center, jaw_width, jaw_height, 16)
    
    # Optional cheekbone definition for realistic styles
    if proportion_style in ['realistic', 'heroic']:
        cheek_offset = size * 0.4
        left_cheek = (center[0] - cheek_offset, center[1], center[2])
        right_cheek = (center[0] + cheek_offset, center[1], center[2])
        
        components['left_cheek'] = create_circle(left_cheek, size * 0.15, 8)
        components['right_cheek'] = create_circle(right_cheek, size * 0.15, 8)
    
    return components

def create_head_anime(
    center: Point = (0, 0, 0),
    width: float = 1.4,
    height: float = 1.7,
    chin_pointedness: float = 0.4,
    proportion_style: ProportionType = 'anime',
    age_group: AgeGroup = 'teen'
) -> Dict[str, PointList]:
    """
    Create anime/manga style head.
    Characterized by pointed chin and large cranium.
    """
    components = {}
    
    # Anime heads typically have specific proportions
    # Large upper head, small pointed chin
    
    # Upper head (cranium area)
    upper_center = (center[0], center[1] + height * 0.15, center[2])
    upper_width = width
    upper_height = height * 0.7
    
    components['upper_head'] = create_ellipse(upper_center, upper_width, upper_height, 24)
    
    # Lower head (jaw/chin area) - more pointed
    lower_center = (center[0], center[1] - height * 0.25, center[2])
    lower_width = width * 0.7
    lower_height = height * 0.5
    
    # Create tapered lower section for pointed chin
    lower_oval = create_ellipse(lower_center, lower_width, lower_height, 20)
    components['lower_head'] = apply_taper(
        lower_oval, 
        taper_factor=chin_pointedness, 
        taper_axis='y', 
        taper_direction='bottom'
    )
    
    return components

def create_head_chibi(
    center: Point = (0, 0, 0),
    size: float = 1.6,
    proportion_style: ProportionType = 'chibi',
    age_group: AgeGroup = 'child'
) -> Dict[str, PointList]:
    """
    Create chibi/super-deformed style head.
    Very large, round, simplified shape.
    """
    components = {}
    
    # Chibi heads are typically very round and large
    # Simple circle or slightly squashed circle
    
    if proportion_style == 'chibi':
        # Perfect circle for maximum cuteness
        components['outline'] = create_circle(center, size, 16)
    else:
        # Slightly vertically squashed for variation
        components['outline'] = create_ellipse(center, size * 2, size * 1.8, 16)
    
    # Optional cheek marks for extra cuteness
    cheek_size = size * 0.1
    cheek_offset = size * 0.6
    
    left_cheek = (center[0] - cheek_offset, center[1] - size * 0.2, center[2])
    right_cheek = (center[0] + cheek_offset, center[1] - size * 0.2, center[2])
    
    components['left_cheek_mark'] = create_circle(left_cheek, cheek_size, 8)
    components['right_cheek_mark'] = create_circle(right_cheek, cheek_size, 8)
    
    return components

# ============================================================================
# ANIMAL-INSPIRED HEAD SHAPES
# ============================================================================

def create_head_feline(
    center: Point = (0, 0, 0),
    size: float = 1.3,
    ear_size: float = 0.4,
    muzzle_size: float = 0.3,
    proportion_style: ProportionType = 'cartoon'
) -> Dict[str, PointList]:
    """
    Create cat-like head shape with pointed ears and small muzzle.
    """
    components = {}
    
    # Main head (circular base)
    components['head'] = create_circle(center, size, 20)
    
    # Cat ears (triangular)
    ear_height = ear_size * 1.5
    ear_offset_x = size * 0.6
    ear_offset_y = size * 0.7
    
    left_ear_center = (center[0] - ear_offset_x, center[1] + ear_offset_y, center[2])
    right_ear_center = (center[0] + ear_offset_x, center[1] + ear_offset_y, center[2])
    
    components['left_ear'] = create_triangle_isosceles(
        left_ear_center, ear_size, ear_height, apex_direction='up'
    )
    components['right_ear'] = create_triangle_isosceles(
        right_ear_center, ear_size, ear_height, apex_direction='up'
    )
    
    # Small muzzle area
    muzzle_center = (center[0], center[1] - size * 0.3, center[2])
    components['muzzle'] = create_ellipse(
        muzzle_center, muzzle_size * 1.5, muzzle_size, 12
    )
    
    return components

def create_head_canine(
    center: Point = (0, 0, 0),
    size: float = 1.3,
    snout_length: float = 0.6,
    ear_type: str = 'pointed',  # 'pointed', 'floppy'
    proportion_style: ProportionType = 'cartoon'
) -> Dict[str, PointList]:
    """
    Create dog-like head shape with elongated snout.
    """
    components = {}
    
    # Main head (slightly oval)
    head_width = size * 1.8
    head_height = size * 1.6
    components['head'] = create_ellipse(center, head_width, head_height, 20)
    
    # Elongated snout
    snout_center = (center[0], center[1] - size * 0.8, center[2])
    snout_width = snout_length * 1.2
    snout_height = snout_length * 0.8
    
    components['snout'] = create_ellipse(snout_center, snout_width, snout_height, 16)
    
    # Ears
    ear_offset_x = size * 0.7
    ear_offset_y = size * 0.5
    
    left_ear_center = (center[0] - ear_offset_x, center[1] + ear_offset_y, center[2])
    right_ear_center = (center[0] + ear_offset_x, center[1] + ear_offset_y, center[2])
    
    if ear_type == 'pointed':
        # Pointed ears like German Shepherd
        ear_width = size * 0.4
        ear_height = size * 0.7
        
        components['left_ear'] = create_triangle_isosceles(
            left_ear_center, ear_width, ear_height, apex_direction='up'
        )
        components['right_ear'] = create_triangle_isosceles(
            right_ear_center, ear_width, ear_height, apex_direction='up'
        )
    else:  # floppy
        # Droopy ears like Beagle
        ear_width = size * 0.5
        ear_height = size * 0.8
        
        components['left_ear'] = create_ellipse(
            left_ear_center, ear_width, ear_height, 12
        )
        components['right_ear'] = create_ellipse(
            right_ear_center, ear_width, ear_height, 12
        )
    
    return components

# ============================================================================
# HEAD ASSEMBLY AND COMBINATION
# ============================================================================

def create_complete_head(
    center: Point = (0, 0, 0),
    head_type: HeadType = 'oval_vertical',
    proportion_style: ProportionType = 'cartoon',
    age_group: AgeGroup = 'adult',
    size_scale: float = 1.0,
    style_modifiers: Optional[Dict[str, Any]] = None
) -> Dict[str, PointList]:
    """
    Create complete head shape with specified parameters.
    Applies style modifiers and returns ready-to-use head.
    """
    if style_modifiers is None:
        style_modifiers = {}
    
    # Head creation function mapping
    head_functions = {
        'circle': create_head_circle,
        'oval_vertical': create_head_oval_vertical,
        'oval_horizontal': create_head_oval_horizontal,
        'square': create_head_square,
        'heart': create_head_heart,
        'diamond': create_head_diamond,
        'pear': create_head_pear,
        'triangular_up': lambda c, **k: create_head_triangular(c, point_direction='up', **k),
        'triangular_down': lambda c, **k: create_head_triangular(c, point_direction='down', **k),
        'egg_up': lambda c, **k: create_head_egg(c, point_direction='up', **k),
        'egg_down': lambda c, **k: create_head_egg(c, point_direction='down', **k),
        'skull': create_head_skull,
        'anime': create_head_anime,
        'chibi': create_head_chibi,
        'feline': create_head_feline,
        'canine': create_head_canine
    }
    
    # Get the appropriate function
    head_func = head_functions.get(head_type, create_head_oval_vertical)
    
    # Create base head
    try:
        head_components = head_func(
            center=center,
            proportion_style=proportion_style,
            age_group=age_group
        )
    except TypeError:
        # Fallback for functions with different signatures
        head_components = head_func(center=center)
    
    # Apply size scaling
    if size_scale != 1.0:
        for component_name, points in head_components.items():
            head_components[component_name] = scale_points(points, size_scale, center)
    
    # Apply style modifiers
    line_style = style_modifiers.get('line_style', 'clean')
    corner_rounding = style_modifiers.get('corner_rounding', 0.0)
    sketch_roughness = style_modifiers.get('sketch_roughness', 0.0)
    
    for component_name, points in head_components.items():
        modified_points = points
        
        # Apply corner rounding
        if corner_rounding > 0:
            modified_points = apply_corner_rounding(modified_points, corner_rounding)
        
        # Apply line style
        if line_style == 'sketchy' and sketch_roughness > 0:
            modified_points = apply_sketchy_style(
                modified_points, roughness=sketch_roughness
            )
        elif line_style == 'clean':
            modified_points = apply_clean_vector_style(modified_points)
        
        head_components[component_name] = modified_points
    
    return head_components

def get_head_feature_positions(
    head_type: HeadType,
    head_size: float = 1.0,
    age_group: AgeGroup = 'adult'
) -> Dict[str, Point]:
    """
    Get standard positioning for facial features based on head shape and age.
    Returns dict with positions for eyes, nose, mouth, etc.
    """
    # Base feature positions (relative to head center)
    base_positions = {
        'left_eye': (-0.3, 0.2, 0),
        'right_eye': (0.3, 0.2, 0),
        'nose': (0, -0.1, 0),
        'mouth': (0, -0.4, 0),
        'left_eyebrow': (-0.3, 0.35, 0),
        'right_eyebrow': (0.3, 0.35, 0)
    }
    
    # Age-based adjustments
    age_adjustments = {
        'baby': {
            'eye_y_offset': -0.1,    # Eyes lower on head
            'feature_spacing': 0.8   # Features closer together
        },
        'child': {
            'eye_y_offset': -0.05,
            'feature_spacing': 0.9
        },
        'teen': {
            'eye_y_offset': 0.0,
            'feature_spacing': 1.0
        },
        'adult': {
            'eye_y_offset': 0.0,
            'feature_spacing': 1.0
        },
        'elderly': {
            'eye_y_offset': 0.05,    # Eyes slightly higher
            'feature_spacing': 1.1   # Features slightly wider
        }
    }
    
    # Head shape adjustments
    shape_adjustments = {
        'circle': {'vertical_scale': 1.0, 'horizontal_scale': 1.0},
        'oval_vertical': {'vertical_scale': 1.2, 'horizontal_scale': 0.9},
        'oval_horizontal': {'vertical_scale': 0.8, 'horizontal_scale': 1.1},
        'square': {'vertical_scale': 0.9, 'horizontal_scale': 0.9},
        'heart': {'vertical_scale': 1.1, 'horizontal_scale': 1.0},
        'pear': {'vertical_scale': 1.0, 'horizontal_scale': 1.1},
        'triangular_up': {'vertical_scale': 1.3, 'horizontal_scale': 0.8},
        'triangular_down': {'vertical_scale': 0.8, 'horizontal_scale': 1.2}
    }
    
    # Get adjustments
    age_adj = age_adjustments.get(age_group, age_adjustments['adult'])
    shape_adj = shape_adjustments.get(head_type, shape_adjustments['circle'])
    
    # Apply adjustments to positions
    adjusted_positions = {}
    
    for feature_name, (x, y, z) in base_positions.items():
        # Apply age adjustments
        if 'eye' in feature_name:
            y += age_adj['eye_y_offset']
        
        # Apply feature spacing
        x *= age_adj['feature_spacing']
        
        # Apply head shape adjustments
        x *= shape_adj['horizontal_scale'] * head_size
        y *= shape_adj['vertical_scale'] * head_size
        
        adjusted_positions[feature_name] = (x, y, z)
    
    return adjusted_positions

def combine_head_with_hair(
    head_components: Dict[str, PointList],
    hair_type: str = 'simple',
    hair_style: str = 'short'
) -> Dict[str, PointList]:
    """
    Add hair to existing head shape.
    Returns combined head + hair components.
    """
    combined = head_components.copy()
    
    # Get head bounds for hair positioning
    if 'outline' in head_components:
        from point_utils import calculate_bounding_box
        min_point, max_point = calculate_bounding_box(head_components['outline'])
        
        head_top = max_point[1]
        head_center_x = (min_point[0] + max_point[0]) / 2
        head_width = max_point[0] - min_point[0]
        
        # Simple hair shapes based on type
        if hair_type == 'simple':
            if hair_style == 'short':
                # Simple cap-like hair
                hair_center = (head_center_x, head_top + head_width * 0.1, 0)
                combined['hair'] = create_ellipse(
                    hair_center, head_width * 1.1, head_width * 0.4, 16
                )
            elif hair_style == 'long':
                # Longer flowing hair
                hair_center = (head_center_x, head_top + head_width * 0.15, 0)
                combined['hair'] = create_ellipse(
                    hair_center, head_width * 1.3, head_width * 0.8, 20
                )
        
        elif hair_type == 'spiky':
            # Create spiky hair with multiple triangular spikes
            spike_count = 6
            spike_size = head_width * 0.2
            
            for i in range(spike_count):
                angle = (i / spike_count) * 2 * math.pi
                spike_x = head_center_x + (head_width * 0.4) * math.cos(angle)
                spike_y = head_top + (head_width * 0.2) * math.sin(angle)
                spike_center = (spike_x, spike_y, 0)
                
                spike_points = create_triangle_isosceles(
                    spike_center, spike_size, spike_size * 1.5, apex_direction='up'
                )
                combined[f'hair_spike_{i}'] = spike_points
        
        elif hair_type == 'curly':
            # Curly hair using multiple small circles
            curl_count = 8
            curl_size = head_width * 0.15
            
            for i in range(curl_count):
                angle = (i / curl_count) * 2 * math.pi
                curl_x = head_center_x + (head_width * 0.5) * math.cos(angle)
                curl_y = head_top + (head_width * 0.3) * math.sin(angle)
                curl_center = (curl_x, curl_y, 0)
                
                combined[f'hair_curl_{i}'] = create_circle(curl_center, curl_size, 12)
    
    return combined

# ============================================================================
# HEAD PROPORTION SYSTEMS
# ============================================================================

def get_proportion_ratios(proportion_style: ProportionType) -> Dict[str, float]:
    """
    Get dimensional ratios for different proportion styles.
    Returns dict with width/height ratios and feature scaling.
    """
    proportion_systems = {
        'realistic': {
            'head_width_ratio': 0.75,      # Width/height ratio
            'cranium_ratio': 0.6,          # Cranium height/total height
            'face_ratio': 0.4,             # Face height/total height
            'eye_level_ratio': 0.5,        # Eye level from top
            'nose_level_ratio': 0.75,      # Nose level from top
            'mouth_level_ratio': 0.85,     # Mouth level from top
            'feature_scale': 1.0
        },
        
        'cartoon': {
            'head_width_ratio': 0.8,
            'cranium_ratio': 0.65,
            'face_ratio': 0.35,
            'eye_level_ratio': 0.45,
            'nose_level_ratio': 0.7,
            'mouth_level_ratio': 0.8,
            'feature_scale': 1.2
        },
        
        'chibi': {
            'head_width_ratio': 0.9,
            'cranium_ratio': 0.75,
            'face_ratio': 0.25,
            'eye_level_ratio': 0.4,
            'nose_level_ratio': 0.65,
            'mouth_level_ratio': 0.75,
            'feature_scale': 1.8
        },
        
        'heroic': {
            'head_width_ratio': 0.7,
            'cranium_ratio': 0.55,
            'face_ratio': 0.45,
            'eye_level_ratio': 0.52,
            'nose_level_ratio': 0.78,
            'mouth_level_ratio': 0.88,
            'feature_scale': 0.9
        },
        
        'anime': {
            'head_width_ratio': 0.72,
            'cranium_ratio': 0.68,
            'face_ratio': 0.32,
            'eye_level_ratio': 0.48,
            'nose_level_ratio': 0.72,
            'mouth_level_ratio': 0.82,
            'feature_scale': 1.4
        }
    }
    
    return proportion_systems.get(proportion_style, proportion_systems['cartoon'])

def apply_age_modifications(
    head_components: Dict[str, PointList],
    age_group: AgeGroup,
    base_size: float = 1.0
) -> Dict[str, PointList]:
    """
    Apply age-specific modifications to head shape.
    Handles proportional changes that occur with aging.
    """
    age_transformations = {
        'baby': {
            'head_scale': 1.3,           # Larger head
            'cranium_emphasis': 1.2,     # Larger cranium
            'jaw_reduction': 0.7,        # Smaller jaw
            'feature_lowering': -0.1,    # Features positioned lower
            'roundness_increase': 0.2    # More rounded features
        },
        
        'child': {
            'head_scale': 1.15,
            'cranium_emphasis': 1.1,
            'jaw_reduction': 0.8,
            'feature_lowering': -0.05,
            'roundness_increase': 0.1
        },
        
        'teen': {
            'head_scale': 1.05,
            'cranium_emphasis': 1.0,
            'jaw_reduction': 0.9,
            'feature_lowering': 0.0,
            'roundness_increase': 0.0
        },
        
        'adult': {
            'head_scale': 1.0,
            'cranium_emphasis': 1.0,
            'jaw_reduction': 1.0,
            'feature_lowering': 0.0,
            'roundness_increase': 0.0
        },
        
        'elderly': {
            'head_scale': 0.95,
            'cranium_emphasis': 0.9,
            'jaw_reduction': 0.9,
            'feature_lowering': 0.05,
            'roundness_increase': -0.1    # More angular
        }
    }
    
    transforms = age_transformations.get(age_group, age_transformations['adult'])
    modified_components = {}
    
    for component_name, points in head_components.items():
        modified_points = points
        
        # Apply overall head scaling
        if transforms['head_scale'] != 1.0:
            # Calculate center for scaling
            from point_utils import calculate_bounding_box
            min_p, max_p = calculate_bounding_box(points)
            center = ((min_p[0] + max_p[0])/2, (min_p[1] + max_p[1])/2, (min_p[2] + max_p[2])/2)
            
            modified_points = scale_points(
                modified_points, transforms['head_scale'], center
            )
        
        # Apply component-specific modifications
        if 'cranium' in component_name and transforms['cranium_emphasis'] != 1.0:
            # Enhance cranium size
            from point_utils import calculate_bounding_box
            min_p, max_p = calculate_bounding_box(modified_points)
            center = ((min_p[0] + max_p[0])/2, (min_p[1] + max_p[1])/2, (min_p[2] + max_p[2])/2)
            
            modified_points = scale_points(
                modified_points, transforms['cranium_emphasis'], center
            )
        
        elif 'jaw' in component_name and transforms['jaw_reduction'] != 1.0:
            # Reduce jaw size
            from point_utils import calculate_bounding_box
            min_p, max_p = calculate_bounding_box(modified_points)
            center = ((min_p[0] + max_p[0])/2, (min_p[1] + max_p[1])/2, (min_p[2] + max_p[2])/2)
            
            modified_points = scale_points(
                modified_points, transforms['jaw_reduction'], center
            )
        
        # Apply roundness modifications
        if transforms['roundness_increase'] != 0.0:
            corner_radius = abs(transforms['roundness_increase']) * base_size * 0.1
            if transforms['roundness_increase'] > 0:
                # Make more rounded
                modified_points = apply_corner_rounding(modified_points, corner_radius)
            # Note: Making more angular would require different approach
        
        modified_components[component_name] = modified_points
    
    return modified_components

# ============================================================================
# HEAD STYLE VARIATIONS
# ============================================================================

def create_stylized_head_variant(
    base_head_type: HeadType,
    style_variation: str,
    center: Point = (0, 0, 0),
    size: float = 1.0
) -> Dict[str, PointList]:
    """
    Create stylized variations of base head shapes.
    
    Args:
        style_variation: 'exaggerated', 'minimalist', 'angular', 'organic', 'abstract'
    """
    # Create base head
    base_head = create_complete_head(
        center=center,
        head_type=base_head_type,
        size_scale=size
    )
    
    if style_variation == 'exaggerated':
        # Exaggerate the characteristic features of the head shape
        for component_name, points in base_head.items():
            if base_head_type == 'heart':
                # Exaggerate the heart shape's pointedness
                base_head[component_name] = apply_taper(
                    points, taper_factor=0.3, taper_axis='y', taper_direction='bottom'
                )
            elif base_head_type == 'square':
                # Make more angular
                base_head[component_name] = apply_corner_rounding(points, 0.0)
            elif 'oval' in base_head_type:
                # Exaggerate the oval proportions
                if 'vertical' in base_head_type:
                    base_head[component_name] = apply_squash_stretch(
                        points, x_scale=0.8, y_scale=1.3
                    )
                else:
                    base_head[component_name] = apply_squash_stretch(
                        points, x_scale=1.3, y_scale=0.8
                    )
    
    elif style_variation == 'minimalist':
        # Simplify and reduce detail
        for component_name, points in base_head.items():
            # Reduce point count for simpler shapes
            if len(points) > 8:
                # Take every nth point to reduce complexity
                step = len(points) // 6
                simplified_points = points[::step] if step > 0 else points
                base_head[component_name] = simplified_points
    
    elif style_variation == 'angular':
        # Make all curves angular
        for component_name, points in base_head.items():
            # Convert to geometric angles
            from shape_modifiers import apply_geometric_style
            base_head[component_name] = apply_geometric_style(points)
    
    elif style_variation == 'organic':
        # Add organic, hand-drawn quality
        for component_name, points in base_head.items():
            from shape_modifiers import apply_sketchy_style
            base_head[component_name] = apply_sketchy_style(
                points, roughness=0.02, multiple_strokes=False
            )
    
    elif style_variation == 'abstract':
        # Create abstract interpretation
        for component_name, points in base_head.items():
            # Apply random deformations while maintaining general shape
            from shape_modifiers import apply_twist
            twisted = apply_twist(points, twist_angle=0.1, twist_axis='z')
            base_head[component_name] = twisted
    
    return base_head

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_recommended_head_type(
    character_personality: List[str],
    character_role: str = 'protagonist',
    age_group: AgeGroup = 'adult'
) -> HeadType:
    """
    Recommend head type based on character traits.
    
    Args:
        character_personality: ['friendly', 'serious', 'cute', 'strong', etc.]
        character_role: 'protagonist', 'antagonist', 'comic_relief', 'wise_mentor'
    """
    personality_mappings = {
        'friendly': ['circle', 'oval_vertical', 'heart'],
        'serious': ['square', 'oval_vertical', 'rectangular'],
        'cute': ['circle', 'chibi', 'heart'],
        'strong': ['square', 'jaw_prominent', 'heroic'],
        'mysterious': ['diamond', 'triangular_down', 'angular'],
        'innocent': ['circle', 'oval_vertical', 'baby_like'],
        'wise': ['oval_vertical', 'distinguished', 'mature'],
        'silly': ['circle', 'exaggerated', 'cartoon'],
        'evil': ['triangular_down', 'angular', 'sharp'],
        'motherly': ['heart', 'soft', 'rounded'],
        'tough': ['square', 'jaw_heavy', 'angular']
    }
    
    role_mappings = {
        'protagonist': ['oval_vertical', 'circle', 'heart'],
        'antagonist': ['triangular_down', 'diamond', 'angular'],
        'comic_relief': ['circle', 'chibi', 'exaggerated'],
        'wise_mentor': ['oval_vertical', 'distinguished', 'mature'],
        'love_interest': ['heart', 'oval_vertical', 'attractive'],
        'sidekick': ['circle', 'friendly', 'supportive']
    }
    
    age_mappings = {
        'baby': ['circle', 'chibi'],
        'child': ['circle', 'oval_vertical'],
        'teen': ['oval_vertical', 'heart'],
        'adult': ['oval_vertical', 'square'],
        'elderly': ['oval_vertical', 'distinguished']
    }
    
    # Collect recommendations from all sources
    recommendations = []
    
    for trait in character_personality:
        if trait in personality_mappings:
            recommendations.extend(personality_mappings[trait])
    
    if character_role in role_mappings:
        recommendations.extend(role_mappings[character_role])
    
    if age_group in age_mappings:
        recommendations.extend(age_mappings[age_group])
    
    # Find most common recommendation
    if recommendations:
        from collections import Counter
        most_common = Counter(recommendations).most_common(1)
        return most_common[0][0]
    
    # Default fallback
    return 'oval_vertical'

def calculate_head_proportions(
    head_type: HeadType,
    body_height: float,
    proportion_style: ProportionType = 'cartoon'
) -> Dict[str, float]:
    """
    Calculate proper head size relative to body height.
    Returns dict with head dimensions.
    """
    # Standard head-to-body ratios
    proportion_ratios = {
        'realistic': {
            'adult': 1/7.5,     # Adult is 7.5 heads tall
            'teen': 1/7.0,
            'child': 1/5.5,
            'baby': 1/4.0
        },
        'cartoon': {
            'adult': 1/5.5,     # More stylized proportions
            'teen': 1/5.0,
            'child': 1/4.0,
            'baby': 1/3.0
        },
        'chibi': {
            'adult': 1/3.0,     # Very large heads
            'teen': 1/2.5,
            'child': 1/2.0,
            'baby': 1/1.5
        },
        'heroic': {
            'adult': 1/8.0,     # Taller, more heroic proportions
            'teen': 1/7.5,
            'child': 1/6.0,
            'baby': 1/4.5
        }
    }
    
    # Get base ratio
    style_ratios = proportion_ratios.get(proportion_style, proportion_ratios['cartoon'])
    
    # Calculate head height
    head_height = body_height * style_ratios.get('adult', 1/6)
    
    # Head width varies by head type
    width_ratios = {
        'circle': 1.0,
        'oval_vertical': 0.8,
        'oval_horizontal': 1.2,
        'square': 0.9,
        'heart': 0.85,
        'diamond': 0.7,
        'pear': 0.95,
        'triangular_up': 0.75,
        'triangular_down': 1.1
    }
    
    head_width = head_height * width_ratios.get(head_type, 0.8)
    
    return {
        'head_height': head_height,
        'head_width': head_width,
        'head_scale': head_height / 2.0,  # Assuming 2.0 is our base head size
        'body_ratio': head_height / body_height
    }