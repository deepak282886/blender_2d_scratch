"""
body_parts.py - Comprehensive Body Parts Library

Creates all types of cartoon body parts: torsos, limbs, hands, feet.
Supports different body types, ages, and animation styles.
"""

import math
from typing import List, Tuple, Optional, Dict, Any, Union
from point_utils import Point, PointList, create_point, translate_points, scale_points, rotate_points_2d
from base_shapes import (
    create_circle, create_ellipse, create_rectangle, create_triangle_isosceles,
    create_line, create_bezier_curve, create_egg_shape
)
from shape_modifiers import (
    apply_squash_stretch, apply_corner_rounding, apply_taper,
    apply_sketchy_style, apply_clean_vector_style, apply_bend, apply_rubber_hose_style
)

# Type aliases
BodyType = str        # 'slim', 'average', 'stocky', 'muscular', 'chubby'
AgeGroup = str        # 'baby', 'child', 'teen', 'adult', 'elderly'
StyleType = str       # 'cartoon', 'anime', 'realistic', 'chibi', 'rubber_hose'
GenderType = str      # 'masculine', 'feminine', 'neutral'

# ============================================================================
# TORSO SHAPES
# ============================================================================

def create_torso_cylinder(
    center: Point = (0, 0, 0),
    width: float = 1.0,
    height: float = 2.0,
    body_type: BodyType = 'average',
    age_group: AgeGroup = 'adult',
    gender: GenderType = 'neutral'
) -> Dict[str, PointList]:
    """
    Create cylindrical torso (classic cartoon style).
    Simple tube-like body shape.
    """
    components = {}
    
    # Age-based modifications
    age_adjustments = {
        'baby': {'width_mult': 1.2, 'height_mult': 0.8, 'roundness': 0.3},
        'child': {'width_mult': 1.1, 'height_mult': 0.9, 'roundness': 0.25},
        'teen': {'width_mult': 0.95, 'height_mult': 1.0, 'roundness': 0.15},
        'adult': {'width_mult': 1.0, 'height_mult': 1.0, 'roundness': 0.1},
        'elderly': {'width_mult': 1.05, 'height_mult': 0.95, 'roundness': 0.12}
    }
    
    # Body type modifications
    body_adjustments = {
        'slim': {'width_mult': 0.8, 'height_mult': 1.1},
        'average': {'width_mult': 1.0, 'height_mult': 1.0},
        'stocky': {'width_mult': 1.3, 'height_mult': 0.9},
        'muscular': {'width_mult': 1.2, 'height_mult': 1.05},
        'chubby': {'width_mult': 1.4, 'height_mult': 0.95}
    }
    
    # Gender modifications
    gender_adjustments = {
        'masculine': {'shoulder_mult': 1.2, 'waist_mult': 1.0, 'hip_mult': 0.9},
        'feminine': {'shoulder_mult': 1.0, 'waist_mult': 0.8, 'hip_mult': 1.1},
        'neutral': {'shoulder_mult': 1.0, 'waist_mult': 1.0, 'hip_mult': 1.0}
    }
    
    # Apply adjustments
    age_adj = age_adjustments.get(age_group, age_adjustments['adult'])
    body_adj = body_adjustments.get(body_type, body_adjustments['average'])
    gender_adj = gender_adjustments.get(gender, gender_adjustments['neutral'])
    
    final_width = width * age_adj['width_mult'] * body_adj['width_mult']
    final_height = height * age_adj['height_mult'] * body_adj['height_mult']
    corner_radius = final_width * age_adj['roundness']
    
    # Create main torso
    components['torso'] = create_rectangle(
        center, final_width, final_height, corner_radius, corner_segments=6
    )
    
    # Add gender-specific shaping for non-cylindrical styles
    if gender != 'neutral':
        # Shoulder area
        shoulder_center = (center[0], center[1] + final_height * 0.3, center[2])
        shoulder_width = final_width * gender_adj['shoulder_mult']
        components['shoulders'] = create_ellipse(
            shoulder_center, shoulder_width, final_height * 0.3, 16
        )
        
        # Waist area (if significantly different)
        if abs(gender_adj['waist_mult'] - 1.0) > 0.1:
            waist_center = (center[0], center[1], center[2])
            waist_width = final_width * gender_adj['waist_mult']
            components['waist'] = create_ellipse(
                waist_center, waist_width, final_height * 0.2, 12
            )
    
    return components

def create_torso_oval(
    center: Point = (0, 0, 0),
    width: float = 1.2,
    height: float = 1.8,
    body_type: BodyType = 'average',
    age_group: AgeGroup = 'adult',
    gender: GenderType = 'neutral'
) -> Dict[str, PointList]:
    """
    Create oval/elliptical torso.
    More organic, rounded body shape.
    """
    components = {}
    
    # Similar adjustments as cylinder but more organic
    age_adjustments = {
        'baby': {'width_mult': 1.3, 'height_mult': 0.7},
        'child': {'width_mult': 1.15, 'height_mult': 0.85},
        'teen': {'width_mult': 0.95, 'height_mult': 1.0},
        'adult': {'width_mult': 1.0, 'height_mult': 1.0},
        'elderly': {'width_mult': 1.1, 'height_mult': 0.9}
    }
    
    body_adjustments = {
        'slim': {'width_mult': 0.75, 'height_mult': 1.15},
        'average': {'width_mult': 1.0, 'height_mult': 1.0},
        'stocky': {'width_mult': 1.4, 'height_mult': 0.85},
        'muscular': {'width_mult': 1.25, 'height_mult': 1.1},
        'chubby': {'width_mult': 1.5, 'height_mult': 0.9}
    }
    
    age_adj = age_adjustments.get(age_group, age_adjustments['adult'])
    body_adj = body_adjustments.get(body_type, body_adjustments['average'])
    
    final_width = width * age_adj['width_mult'] * body_adj['width_mult']
    final_height = height * age_adj['height_mult'] * body_adj['height_mult']
    
    components['torso'] = create_ellipse(center, final_width, final_height, 20)
    
    return components

def create_torso_pear(
    center: Point = (0, 0, 0),
    width: float = 1.0,
    height: float = 1.9,
    body_type: BodyType = 'average',
    age_group: AgeGroup = 'adult',
    gender: GenderType = 'feminine'
) -> Dict[str, PointList]:
    """
    Create pear-shaped torso (narrow shoulders, wide hips).
    Common for feminine body types.
    """
    components = {}
    
    # Create base oval
    base_oval = create_ellipse(center, width, height, 24)
    
    # Apply pear shaping (wider bottom)
    taper_strength = 0.6 if gender == 'feminine' else 0.8
    components['torso'] = apply_taper(
        base_oval, 
        taper_factor=taper_strength, 
        taper_axis='y', 
        taper_direction='top'
    )
    
    return components

def create_torso_inverted_triangle(
    center: Point = (0, 0, 0),
    width: float = 1.0,
    height: float = 1.9,
    body_type: BodyType = 'muscular',
    age_group: AgeGroup = 'adult',
    gender: GenderType = 'masculine'
) -> Dict[str, PointList]:
    """
    Create inverted triangle torso (wide shoulders, narrow waist).
    Common for masculine/heroic body types.
    """
    components = {}
    
    # Create base rectangle
    base_rect = create_rectangle(center, width, height, corner_radius=width*0.1)
    
    # Apply inverted triangle shaping (wider top)
    taper_strength = 0.7 if gender == 'masculine' else 0.85
    components['torso'] = apply_taper(
        base_rect, 
        taper_factor=taper_strength, 
        taper_axis='y', 
        taper_direction='bottom'
    )
    
    return components

def create_torso_hourglass(
    center: Point = (0, 0, 0),
    width: float = 1.0,
    height: float = 1.9,
    waist_factor: float = 0.7,
    body_type: BodyType = 'average',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create hourglass torso shape (defined waist).
    """
    components = {}
    
    # Create three sections: chest, waist, hips
    chest_center = (center[0], center[1] + height * 0.25, center[2])
    waist_center = center
    hip_center = (center[0], center[1] - height * 0.25, center[2])
    
    section_height = height * 0.35
    
    # Chest section
    components['chest'] = create_ellipse(
        chest_center, width, section_height, 12
    )
    
    # Waist section (narrower)
    waist_width = width * waist_factor
    components['waist'] = create_ellipse(
        waist_center, waist_width, section_height * 0.6, 12
    )
    
    # Hip section
    components['hips'] = create_ellipse(
        hip_center, width, section_height, 12
    )
    
    return components

# ============================================================================
# LIMB SHAPES (ARMS AND LEGS)
# ============================================================================

def create_limb_tube(
    start_point: Point,
    end_point: Point,
    thickness: float = 0.3,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult',
    muscle_definition: str = 'none'  # 'none', 'slight', 'defined', 'bulky'
) -> Dict[str, PointList]:
    """
    Create tube-like limb (arms or legs).
    Classic cartoon style with consistent thickness.
    """
    components = {}
    
    # Calculate limb direction and length
    dx = end_point[0] - start_point[0]
    dy = end_point[1] - start_point[1]
    length = math.sqrt(dx*dx + dy*dy)
    
    if length == 0:
        return components
    
    # Unit vector along limb
    unit_x = dx / length
    unit_y = dy / length
    
    # Perpendicular vector for thickness
    perp_x = -unit_y
    perp_y = unit_x
    
    # Age-based thickness adjustments
    age_thickness = {
        'baby': thickness * 1.2,
        'child': thickness * 1.1,
        'teen': thickness * 0.95,
        'adult': thickness,
        'elderly': thickness * 0.9
    }.get(age_group, thickness)
    
    # Style-based modifications
    if style == 'rubber_hose':
        # Create flexible tube with multiple segments
        segments = max(8, int(length / 0.3))
        segment_length = length / segments
        
        points = []
        for i in range(segments + 1):
            t = i / segments
            
            # Position along limb
            pos_x = start_point[0] + dx * t
            pos_y = start_point[1] + dy * t
            
            # Add slight curve for rubber hose flexibility
            curve_offset = math.sin(t * math.pi) * age_thickness * 0.2
            pos_x += perp_x * curve_offset
            pos_y += perp_y * curve_offset
            
            points.append((pos_x, pos_y, start_point[2]))
        
        # Create tube around the curved center line
        tube_points = []
        for i, center_point in enumerate(points):
            # Add points on both sides of center line
            offset_x = perp_x * age_thickness
            offset_y = perp_y * age_thickness
            
            side1 = (center_point[0] + offset_x, center_point[1] + offset_y, center_point[2])
            side2 = (center_point[0] - offset_x, center_point[1] - offset_y, center_point[2])
            
            if i == 0:
                tube_points.extend([side1, side2])
            else:
                tube_points.insert(-1, side1)
                tube_points.append(side2)
        
        components['limb'] = tube_points
        
    else:
        # Standard rectangular limb
        # Create rectangle along the limb direction
        half_thickness = age_thickness / 2
        
        # Four corners of rectangle
        corner1 = (start_point[0] + perp_x * half_thickness, 
                  start_point[1] + perp_y * half_thickness, start_point[2])
        corner2 = (start_point[0] - perp_x * half_thickness, 
                  start_point[1] - perp_y * half_thickness, start_point[2])
        corner3 = (end_point[0] - perp_x * half_thickness, 
                  end_point[1] - perp_y * half_thickness, end_point[2])
        corner4 = (end_point[0] + perp_x * half_thickness, 
                  end_point[1] + perp_y * half_thickness, end_point[2])
        
        limb_points = [corner1, corner2, corner3, corner4]
        
        # Apply corner rounding for softer look
        corner_radius = age_thickness * 0.2 if style == 'cartoon' else 0
        if corner_radius > 0:
            limb_points = apply_corner_rounding(limb_points, corner_radius)
        
        components['limb'] = limb_points
    
    # Add muscle definition if requested
    if muscle_definition != 'none':
        muscle_components = create_muscle_definition(
            start_point, end_point, age_thickness, muscle_definition
        )
        components.update(muscle_components)
    
    return components

def create_limb_tapered(
    start_point: Point,
    end_point: Point,
    start_thickness: float = 0.4,
    end_thickness: float = 0.25,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create tapered limb (thicker at one end).
    Good for more realistic proportions.
    """
    components = {}
    
    # Calculate limb properties
    dx = end_point[0] - start_point[0]
    dy = end_point[1] - start_point[1]
    length = math.sqrt(dx*dx + dy*dy)
    
    if length == 0:
        return components
    
    unit_x = dx / length
    unit_y = dy / length
    perp_x = -unit_y
    perp_y = unit_x
    
    # Create tapered shape
    segments = 12
    points = []
    
    for i in range(segments + 1):
        t = i / segments
        
        # Interpolate thickness
        current_thickness = start_thickness + (end_thickness - start_thickness) * t
        half_thickness = current_thickness / 2
        
        # Position along limb
        pos_x = start_point[0] + dx * t
        pos_y = start_point[1] + dy * t
        
        # Points on both sides
        if i == 0:
            # Start cap
            side1 = (pos_x + perp_x * half_thickness, pos_y + perp_y * half_thickness, start_point[2])
            side2 = (pos_x - perp_x * half_thickness, pos_y - perp_y * half_thickness, start_point[2])
            points.extend([side1, side2])
        elif i == segments:
            # End cap
            side1 = (pos_x + perp_x * half_thickness, pos_y + perp_y * half_thickness, start_point[2])
            side2 = (pos_x - perp_x * half_thickness, pos_y - perp_y * half_thickness, start_point[2])
            points.insert(-1, side1)
            points.append(side2)
        else:
            # Middle sections
            side1 = (pos_x + perp_x * half_thickness, pos_y + perp_y * half_thickness, start_point[2])
            side2 = (pos_x - perp_x * half_thickness, pos_y - perp_y * half_thickness, start_point[2])
            points.insert(i, side1)
            points.insert(-i, side2)
    
    components['limb'] = points
    
    return components

def create_limb_segmented(
    start_point: Point,
    end_point: Point,
    segment_count: int = 3,
    thickness: float = 0.3,
    joint_size: float = 0.35,
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """
    Create segmented limb with visible joints.
    Good for robotic or mechanical characters.
    """
    components = {}
    
    # Calculate segment positions
    dx = end_point[0] - start_point[0]
    dy = end_point[1] - start_point[1]
    
    segment_dx = dx / segment_count
    segment_dy = dy / segment_count
    
    for i in range(segment_count):
        # Segment start and end
        seg_start = (
            start_point[0] + segment_dx * i,
            start_point[1] + segment_dy * i,
            start_point[2]
        )
        seg_end = (
            start_point[0] + segment_dx * (i + 1),
            start_point[1] + segment_dy * (i + 1),
            start_point[2]
        )
        
        # Create segment
        segment = create_limb_tube(seg_start, seg_end, thickness, style)
        components[f'segment_{i}'] = segment['limb']
        
        # Create joint at end of segment (except last)
        if i < segment_count - 1:
            joint_center = seg_end
            components[f'joint_{i}'] = create_circle(joint_center, joint_size, 12)
    
    return components

# ============================================================================
# HAND SHAPES
# ============================================================================

def create_hand_circle(
    center: Point = (0, 0, 0),
    size: float = 0.25,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create simple circular hand.
    Classic cartoon style, very simplified.
    """
    components = {}
    
    # Age-based size adjustments
    age_multipliers = {
        'baby': 0.8,
        'child': 0.9,
        'teen': 0.95,
        'adult': 1.0,
        'elderly': 1.05
    }
    
    final_size = size * age_multipliers.get(age_group, 1.0)
    
    components['hand'] = create_circle(center, final_size, 12)
    
    return components

def create_hand_mitten(
    center: Point = (0, 0, 0),
    width: float = 0.4,
    height: float = 0.5,
    thumb_size: float = 0.15,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create mitten-style hand (thumb + finger group).
    Classic animation style.
    """
    components = {}
    
    # Age adjustments
    if age_group in ['baby', 'child']:
        width *= 0.9
        height *= 0.85
        thumb_size *= 0.8
    
    # Main hand shape (oval)
    components['palm'] = create_ellipse(center, width, height, 16)
    
    # Thumb
    thumb_offset_x = width * 0.6
    thumb_offset_y = height * 0.2
    thumb_center = (center[0] - thumb_offset_x, center[1] + thumb_offset_y, center[2])
    
    components['thumb'] = create_ellipse(thumb_center, thumb_size * 1.5, thumb_size, 12)
    
    return components

def create_hand_four_finger(
    center: Point = (0, 0, 0),
    palm_width: float = 0.3,
    palm_height: float = 0.35,
    finger_length: float = 0.25,
    finger_width: float = 0.08,
    thumb_size: float = 0.12,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create four-fingered hand (cartoon standard).
    Individual fingers and thumb.
    """
    components = {}
    
    # Age adjustments
    age_adjustments = {
        'baby': {'finger_mult': 0.7, 'palm_mult': 0.8},
        'child': {'finger_mult': 0.8, 'palm_mult': 0.9},
        'teen': {'finger_mult': 0.9, 'palm_mult': 0.95},
        'adult': {'finger_mult': 1.0, 'palm_mult': 1.0},
        'elderly': {'finger_mult': 1.0, 'palm_mult': 1.05}
    }
    
    adj = age_adjustments.get(age_group, age_adjustments['adult'])
    
    final_palm_width = palm_width * adj['palm_mult']
    final_palm_height = palm_height * adj['palm_mult']
    final_finger_length = finger_length * adj['finger_mult']
    final_finger_width = finger_width * adj['finger_mult']
    
    # Palm
    components['palm'] = create_ellipse(center, final_palm_width, final_palm_height, 12)
    
    # Four fingers
    finger_spacing = final_palm_width / 4
    finger_start_y = center[1] + final_palm_height * 0.4
    
    for i in range(4):
        finger_x = center[0] - final_palm_width * 0.375 + i * finger_spacing
        finger_start = (finger_x, finger_start_y, center[2])
        finger_end = (finger_x, finger_start_y + final_finger_length, center[2])
        
        finger_limb = create_limb_tube(
            finger_start, finger_end, final_finger_width, style, age_group
        )
        components[f'finger_{i}'] = finger_limb['limb']
    
    # Thumb (positioned to the side)
    thumb_x = center[0] - final_palm_width * 0.6
    thumb_y = center[1] + final_palm_height * 0.1
    thumb_center = (thumb_x, thumb_y, center[2])
    
    components['thumb'] = create_ellipse(thumb_center, thumb_size * 1.5, thumb_size, 10)
    
    return components

def create_hand_five_finger(
    center: Point = (0, 0, 0),
    palm_width: float = 0.35,
    palm_height: float = 0.4,
    finger_lengths: List[float] = [0.22, 0.28, 0.26, 0.2, 0.15],  # thumb, index, middle, ring, pinky
    style: StyleType = 'realistic',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create realistic five-fingered hand.
    More detailed for realistic styles.
    """
    components = {}
    
    # Palm
    components['palm'] = create_ellipse(center, palm_width, palm_height, 16)
    
    # Five fingers with different lengths
    finger_names = ['thumb', 'index', 'middle', 'ring', 'pinky']
    finger_width = 0.06
    
    # Four main fingers
    finger_spacing = palm_width / 4
    finger_start_y = center[1] + palm_height * 0.3
    
    for i in range(1, 5):  # Skip thumb (index 0)
        finger_x = center[0] - palm_width * 0.375 + (i-1) * finger_spacing
        finger_start = (finger_x, finger_start_y, center[2])
        finger_end = (finger_x, finger_start_y + finger_lengths[i], center[2])
        
        finger_limb = create_limb_tube(
            finger_start, finger_end, finger_width, style, age_group
        )
        components[finger_names[i]] = finger_limb['limb']
    
    # Thumb (angled)
    thumb_x = center[0] - palm_width * 0.5
    thumb_y = center[1] - palm_height * 0.1
    thumb_start = (thumb_x, thumb_y, center[2])
    thumb_end = (thumb_x - finger_lengths[0] * 0.7, thumb_y + finger_lengths[0] * 0.7, center[2])
    
    thumb_limb = create_limb_tube(thumb_start, thumb_end, finger_width * 1.2, style, age_group)
    components['thumb'] = thumb_limb['limb']
    
    return components

def create_hand_claw(
    center: Point = (0, 0, 0),
    claw_count: int = 3,
    claw_length: float = 0.3,
    claw_sharpness: float = 0.8,
    palm_size: float = 0.25,
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """
    Create claw-like hand for monsters or animals.
    """
    components = {}
    
    # Palm (circular)
    components['palm'] = create_circle(center, palm_size, 12)
    
    # Claws arranged in a fan
    for i in range(claw_count):
        angle = (i / (claw_count - 1) - 0.5) * math.pi * 0.6  # 60-degree spread
        
        claw_start_x = center[0] + palm_size * 0.8 * math.cos(angle + math.pi/2)
        claw_start_y = center[1] + palm_size * 0.8 * math.sin(angle + math.pi/2)
        claw_start = (claw_start_x, claw_start_y, center[2])
        
        claw_end_x = claw_start_x + claw_length * math.cos(angle + math.pi/2)
        claw_end_y = claw_start_y + claw_length * math.sin(angle + math.pi/2)
        claw_end = (claw_end_x, claw_end_y, center[2])
        
        # Create pointed claw
        claw_base_width = 0.08
        claw_tip_width = 0.02
        
        claw_limb = create_limb_tapered(
            claw_start, claw_end, claw_base_width, claw_tip_width, style
        )
        components[f'claw_{i}'] = claw_limb['limb']
    
    return components

# ============================================================================
# FOOT SHAPES
# ============================================================================

def create_foot_oval(
    center: Point = (0, 0, 0),
    length: float = 0.6,
    width: float = 0.25,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create simple oval foot.
    Basic cartoon foot shape.
    """
    components = {}
    
    # Age adjustments
    age_multipliers = {
        'baby': {'length': 0.7, 'width': 1.1},
        'child': {'length': 0.8, 'width': 1.05},
        'teen': {'length': 0.9, 'width': 1.0},
        'adult': {'length': 1.0, 'width': 1.0},
        'elderly': {'length': 1.0, 'width': 0.95}
    }
    
    mult = age_multipliers.get(age_group, age_multipliers['adult'])
    final_length = length * mult['length']
    final_width = width * mult['width']
    
    components['foot'] = create_ellipse(center, final_length, final_width, 16)
    
    return components

def create_foot_with_toes(
    center: Point = (0, 0, 0),
    foot_length: float = 0.6,
    foot_width: float = 0.25,
    toe_count: int = 3,
    toe_size: float = 0.08,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create foot with individual toes.
    More detailed cartoon foot.
    """
    components = {}
    
    # Main foot shape (without toes)
    foot_center = (center[0] - foot_length * 0.15, center[1], center[2])
    components['foot'] = create_ellipse(foot_center, foot_length * 0.8, foot_width, 16)
    
    # Toes at the front
    toe_spacing = foot_width / (toe_count + 1)
    toe_start_x = center[0] + foot_length * 0.3
    
    for i in range(toe_count):
        toe_y = center[1] - foot_width * 0.4 + (i + 1) * toe_spacing
        toe_center = (toe_start_x, toe_y, center[2])
        
        # Middle toe slightly larger
        current_toe_size = toe_size * (1.2 if i == toe_count // 2 else 1.0)
        components[f'toe_{i}'] = create_circle(toe_center, current_toe_size, 8)
    
    return components

def create_foot_shoe(
    center: Point = (0, 0, 0),
    shoe_length: float = 0.7,
    shoe_width: float = 0.3,
    heel_height: float = 0.1,
    shoe_type: str = 'sneaker',  # 'sneaker', 'boot', 'dress', 'sandal'
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult'
) -> Dict[str, PointList]:
    """
    Create foot with shoe.
    Different shoe types for character variety.
    """
    components = {}
    
    if shoe_type == 'sneaker':
        # Casual sneaker shape
        sole_thickness = 0.05
        
        # Main shoe body
        shoe_center = (center[0], center[1] + sole_thickness, center[2])
        components['shoe_upper'] = create_ellipse(
            shoe_center, shoe_length, shoe_width, 16
        )
        
        # Sole
        sole_center = (center[0], center[1] - sole_thickness, center[2])
        components['sole'] = create_ellipse(
            sole_center, shoe_length * 1.1, shoe_width * 0.6, 12
        )
        
        # Toe cap
        toe_cap_center = (center[0] + shoe_length * 0.25, center[1] + sole_thickness, center[2])
        components['toe_cap'] = create_ellipse(
            toe_cap_center, shoe_length * 0.4, shoe_width * 0.8, 12
        )
    
    elif shoe_type == 'boot':
        # Taller boot extending up ankle
        boot_height = shoe_width * 2
        
        # Boot shaft (vertical part)
        shaft_center = (center[0] - shoe_length * 0.2, center[1] + boot_height * 0.4, center[2])
        components['boot_shaft'] = create_rectangle(
            shaft_center, shoe_length * 0.6, boot_height, corner_radius=0.05
        )
        
        # Foot part
        foot_center = (center[0], center[1], center[2])
        components['boot_foot'] = create_ellipse(
            foot_center, shoe_length, shoe_width, 16
        )
        
        # Heel
        if heel_height > 0:
            heel_center = (center[0] - shoe_length * 0.35, center[1] - shoe_width * 0.3, center[2])
            components['heel'] = create_rectangle(
                heel_center, 0.1, heel_height
            )
    
    elif shoe_type == 'dress':
        # Formal dress shoe
        components['shoe'] = create_ellipse(center, shoe_length, shoe_width, 20)
        
        # Optional heel for feminine dress shoes
        if heel_height > 0:
            heel_center = (center[0] - shoe_length * 0.3, center[1] - shoe_width * 0.4, center[2])
            heel_width = 0.08
            components['heel'] = create_rectangle(
                heel_center, heel_width, heel_height
            )
    
    elif shoe_type == 'sandal':
        # Open sandal with straps
        # Sole
        components['sole'] = create_ellipse(center, shoe_length, shoe_width, 16)
        
        # Toe strap
        toe_strap_center = (center[0] + shoe_length * 0.2, center[1], center[2])
        components['toe_strap'] = create_rectangle(
            toe_strap_center, shoe_length * 0.4, 0.06
        )
        
        # Ankle strap
        ankle_strap_center = (center[0] - shoe_length * 0.1, center[1], center[2])
        components['ankle_strap'] = create_rectangle(
            ankle_strap_center, shoe_length * 0.3, 0.06
        )
    
    return components

def create_foot_paw(
    center: Point = (0, 0, 0),
    paw_size: float = 0.4,
    pad_count: int = 4,
    claw_count: int = 3,
    style: StyleType = 'cartoon'
) -> Dict[str, PointList]:
    """
    Create animal paw with pads and claws.
    """
    components = {}
    
    # Main paw pad
    components['main_pad'] = create_ellipse(center, paw_size, paw_size * 0.8, 16)
    
    # Toe pads
    pad_size = paw_size * 0.2
    for i in range(pad_count):
        angle = (i / pad_count) * math.pi - math.pi * 0.5
        pad_distance = paw_size * 0.6
        
        pad_x = center[0] + pad_distance * math.cos(angle)
        pad_y = center[1] + pad_distance * math.sin(angle)
        pad_center = (pad_x, pad_y, center[2])
        
        components[f'toe_pad_{i}'] = create_ellipse(
            pad_center, pad_size, pad_size * 0.8, 10
        )
    
    # Claws (if requested)
    if claw_count > 0:
        claw_length = paw_size * 0.3
        for i in range(min(claw_count, pad_count)):
            angle = (i / pad_count) * math.pi - math.pi * 0.5
            
            # Claw starts from toe pad edge
            pad_distance = paw_size * 0.6
            claw_start_x = center[0] + pad_distance * math.cos(angle)
            claw_start_y = center[1] + pad_distance * math.sin(angle)
            
            claw_end_x = claw_start_x + claw_length * math.cos(angle)
            claw_end_y = claw_start_y + claw_length * math.sin(angle)
            
            # Small triangular claw
            claw_points = create_triangle_isosceles(
                (claw_end_x, claw_end_y, center[2]), 
                0.04, claw_length * 0.8, 
                apex_direction='up' if angle > 0 else 'down'
            )
            components[f'claw_{i}'] = claw_points
    
    return components

# ============================================================================
# MUSCLE DEFINITION SYSTEM
# ============================================================================

def create_muscle_definition(
    start_point: Point,
    end_point: Point,
    base_thickness: float,
    definition_level: str = 'slight'  # 'slight', 'defined', 'bulky'
) -> Dict[str, PointList]:
    """
    Add muscle definition to limbs.
    Creates additional muscle shapes along the limb.
    """
    components = {}
    
    if definition_level == 'none':
        return components
    
    # Calculate limb properties
    dx = end_point[0] - start_point[0]
    dy = end_point[1] - start_point[1]
    length = math.sqrt(dx*dx + dy*dy)
    
    if length == 0:
        return components
    
    # Muscle sizes based on definition level
    muscle_sizes = {
        'slight': {'bicep': base_thickness * 1.2, 'forearm': base_thickness * 1.1},
        'defined': {'bicep': base_thickness * 1.4, 'forearm': base_thickness * 1.2},
        'bulky': {'bicep': base_thickness * 1.8, 'forearm': base_thickness * 1.4}
    }
    
    sizes = muscle_sizes.get(definition_level, muscle_sizes['slight'])
    
    # Upper muscle (bicep area)
    upper_center_t = 0.3  # 30% along the limb
    upper_center = (
        start_point[0] + dx * upper_center_t,
        start_point[1] + dy * upper_center_t,
        start_point[2]
    )
    
    components['upper_muscle'] = create_ellipse(
        upper_center, sizes['bicep'] * 0.8, sizes['bicep'], 12
    )
    
    # Lower muscle (forearm area)
    lower_center_t = 0.7  # 70% along the limb
    lower_center = (
        start_point[0] + dx * lower_center_t,
        start_point[1] + dy * lower_center_t,
        start_point[2]
    )
    
    components['lower_muscle'] = create_ellipse(
        lower_center, sizes['forearm'] * 0.8, sizes['forearm'], 12
    )
    
    return components

# ============================================================================
# COMPLETE BODY ASSEMBLY
# ============================================================================

def create_complete_arm(
    shoulder_point: Point,
    hand_point: Point,
    elbow_bend: float = 0.3,
    upper_arm_thickness: float = 0.3,
    forearm_thickness: float = 0.25,
    hand_type: str = 'mitten',
    hand_size: float = 0.25,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult',
    muscle_definition: str = 'none'
) -> Dict[str, PointList]:
    """
    Create complete arm with upper arm, forearm, and hand.
    """
    components = {}
    
    # Calculate elbow position
    # Simple approach: place elbow at midpoint with bend offset
    mid_x = (shoulder_point[0] + hand_point[0]) / 2
    mid_y = (shoulder_point[1] + hand_point[1]) / 2
    
    # Calculate perpendicular offset for elbow bend
    arm_dx = hand_point[0] - shoulder_point[0]
    arm_dy = hand_point[1] - shoulder_point[1]
    arm_length = math.sqrt(arm_dx*arm_dx + arm_dy*arm_dy)
    
    if arm_length > 0:
        # Perpendicular vector for bend
        perp_x = -arm_dy / arm_length
        perp_y = arm_dx / arm_length
        
        elbow_point = (
            mid_x + perp_x * elbow_bend,
            mid_y + perp_y * elbow_bend,
            shoulder_point[2]
        )
    else:
        elbow_point = (mid_x, mid_y, shoulder_point[2])
    
    # Create upper arm
    upper_arm = create_limb_tube(
        shoulder_point, elbow_point, upper_arm_thickness, style, age_group, muscle_definition
    )
    components['upper_arm'] = upper_arm['limb']
    
    # Add upper arm muscles if defined
    if muscle_definition != 'none':
        upper_muscles = create_muscle_definition(
            shoulder_point, elbow_point, upper_arm_thickness, muscle_definition
        )
        for muscle_name, muscle_points in upper_muscles.items():
            components[f'upper_arm_{muscle_name}'] = muscle_points
    
    # Create forearm
    forearm = create_limb_tube(
        elbow_point, hand_point, forearm_thickness, style, age_group, muscle_definition
    )
    components['forearm'] = forearm['limb']
    
    # Add forearm muscles if defined
    if muscle_definition != 'none':
        forearm_muscles = create_muscle_definition(
            elbow_point, hand_point, forearm_thickness, muscle_definition
        )
        for muscle_name, muscle_points in forearm_muscles.items():
            components[f'forearm_{muscle_name}'] = muscle_points
    
    # Create elbow joint
    components['elbow'] = create_circle(elbow_point, max(upper_arm_thickness, forearm_thickness) * 0.6, 12)
    
    # Create hand
    hand_functions = {
        'circle': create_hand_circle,
        'mitten': create_hand_mitten,
        'four_finger': create_hand_four_finger,
        'five_finger': create_hand_five_finger,
        'claw': create_hand_claw
    }
    
    hand_func = hand_functions.get(hand_type, create_hand_mitten)
    hand_components = hand_func(hand_point, style=style, age_group=age_group)
    
    for hand_part_name, hand_points in hand_components.items():
        components[f'hand_{hand_part_name}'] = hand_points
    
    return components

def create_complete_leg(
    hip_point: Point,
    foot_point: Point,
    knee_bend: float = 0.2,
    thigh_thickness: float = 0.35,
    shin_thickness: float = 0.28,
    foot_type: str = 'oval',
    foot_size: float = 0.6,
    style: StyleType = 'cartoon',
    age_group: AgeGroup = 'adult',
    muscle_definition: str = 'none'
) -> Dict[str, PointList]:
    """
    Create complete leg with thigh, shin, and foot.
    """
    components = {}
    
    # Calculate knee position
    mid_x = (hip_point[0] + foot_point[0]) / 2
    mid_y = (hip_point[1] + foot_point[1]) / 2
    
    # Calculate perpendicular offset for knee bend
    leg_dx = foot_point[0] - hip_point[0]
    leg_dy = foot_point[1] - hip_point[1]
    leg_length = math.sqrt(leg_dx*leg_dx + leg_dy*leg_dy)
    
    if leg_length > 0:
        # Perpendicular vector for bend
        perp_x = -leg_dy / leg_length
        perp_y = leg_dx / leg_length
        
        knee_point = (
            mid_x + perp_x * knee_bend,
            mid_y + perp_y * knee_bend,
            hip_point[2]
        )
    else:
        knee_point = (mid_x, mid_y, hip_point[2])
    
    # Create thigh
    thigh = create_limb_tube(
        hip_point, knee_point, thigh_thickness, style, age_group, muscle_definition
    )
    components['thigh'] = thigh['limb']
    
    # Add thigh muscles if defined
    if muscle_definition != 'none':
        thigh_muscles = create_muscle_definition(
            hip_point, knee_point, thigh_thickness, muscle_definition
        )
        for muscle_name, muscle_points in thigh_muscles.items():
            components[f'thigh_{muscle_name}'] = muscle_points
    
    # Create shin
    shin = create_limb_tube(
        knee_point, foot_point, shin_thickness, style, age_group, muscle_definition
    )
    components['shin'] = shin['limb']
    
    # Add shin muscles if defined
    if muscle_definition != 'none':
        shin_muscles = create_muscle_definition(
            knee_point, foot_point, shin_thickness, muscle_definition
        )
        for muscle_name, muscle_points in shin_muscles.items():
            components[f'shin_{muscle_name}'] = muscle_points
    
    # Create knee joint
    components['knee'] = create_circle(knee_point, max(thigh_thickness, shin_thickness) * 0.7, 12)
    
    # Create foot
    foot_functions = {
        'oval': create_foot_oval,
        'with_toes': create_foot_with_toes,
        'shoe': create_foot_shoe,
        'paw': create_foot_paw
    }
    
    foot_func = foot_functions.get(foot_type, create_foot_oval)
    foot_components = foot_func(foot_point, style=style, age_group=age_group)
    
    for foot_part_name, foot_points in foot_components.items():
        components[f'foot_{foot_part_name}'] = foot_points
    
    return components

# ============================================================================
# BODY PROPORTION SYSTEMS
# ============================================================================

def get_body_proportions(
    proportion_style: str = 'cartoon',
    age_group: AgeGroup = 'adult',
    body_type: BodyType = 'average'
) -> Dict[str, float]:
    """
    Get standard body proportions for different styles and ages.
    Returns ratios relative to head size.
    """
    base_proportions = {
        'realistic': {
            'adult': {
                'total_height': 7.5,  # heads tall
                'torso_height': 2.5,
                'arm_length': 2.8,
                'leg_length': 4.0,
                'shoulder_width': 2.0,
                'hip_width': 1.5
            },
            'teen': {
                'total_height': 7.0,
                'torso_height': 2.3,
                'arm_length': 2.6,
                'leg_length': 3.8,
                'shoulder_width': 1.8,
                'hip_width': 1.4
            },
            'child': {
                'total_height': 5.5,
                'torso_height': 2.0,
                'arm_length': 2.0,
                'leg_length': 2.8,
                'shoulder_width': 1.5,
                'hip_width': 1.3
            },
            'baby': {
                'total_height': 4.0,
                'torso_height': 1.5,
                'arm_length': 1.3,
                'leg_length': 1.8,
                'shoulder_width': 1.2,
                'hip_width': 1.2
            }
        },
        'cartoon': {
            'adult': {
                'total_height': 5.5,
                'torso_height': 2.0,
                'arm_length': 2.2,
                'leg_length': 2.8,
                'shoulder_width': 1.8,
                'hip_width': 1.4
            },
            'teen': {
                'total_height': 5.0,
                'torso_height': 1.8,
                'arm_length': 2.0,
                'leg_length': 2.5,
                'shoulder_width': 1.6,
                'hip_width': 1.3
            },
            'child': {
                'total_height': 4.0,
                'torso_height': 1.5,
                'arm_length': 1.5,
                'leg_length': 2.0,
                'shoulder_width': 1.3,
                'hip_width': 1.2
            },
            'baby': {
                'total_height': 3.0,
                'torso_height': 1.2,
                'arm_length': 1.0,
                'leg_length': 1.3,
                'shoulder_width': 1.0,
                'hip_width': 1.0
            }
        },
        'chibi': {
            'adult': {
                'total_height': 3.0,
                'torso_height': 1.0,
                'arm_length': 1.0,
                'leg_length': 1.5,
                'shoulder_width': 1.2,
                'hip_width': 1.0
            }
        }
    }
    
    # Get base proportions
    style_props = base_proportions.get(proportion_style, base_proportions['cartoon'])
    age_props = style_props.get(age_group, style_props['adult'])
    
    # Apply body type modifications
    body_type_mods = {
        'slim': {'torso_width_mult': 0.8, 'limb_thickness_mult': 0.9},
        'average': {'torso_width_mult': 1.0, 'limb_thickness_mult': 1.0},
        'stocky': {'torso_width_mult': 1.3, 'limb_thickness_mult': 1.1},
        'muscular': {'torso_width_mult': 1.2, 'limb_thickness_mult': 1.2},
        'chubby': {'torso_width_mult': 1.4, 'limb_thickness_mult': 1.1}
    }
    
    mods = body_type_mods.get(body_type, body_type_mods['average'])
    
    # Apply modifications
    final_props = age_props.copy()
    final_props['shoulder_width'] *= mods['torso_width_mult']
    final_props['hip_width'] *= mods['torso_width_mult']
    final_props['limb_thickness_multiplier'] = mods['limb_thickness_mult']
    
    return final_props

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def calculate_joint_positions(
    body_center: Point,
    head_size: float,
    proportions: Dict[str, float]
) -> Dict[str, Point]:
    """
    Calculate standard joint positions based on proportions.
    Returns dict with positions for all major joints.
    """
    positions = {}
    
    # Head position (top of body)
    head_y = body_center[1] + (proportions['total_height'] * head_size) / 2
    positions['head_center'] = (body_center[0], head_y - head_size/2, body_center[2])
    
    # Neck (base of head)
    neck_y = head_y - head_size
    positions['neck'] = (body_center[0], neck_y, body_center[2])
    
    # Shoulders
    shoulder_y = neck_y - head_size * 0.3
    shoulder_width = proportions['shoulder_width'] * head_size
    positions['left_shoulder'] = (body_center[0] - shoulder_width/2, shoulder_y, body_center[2])
    positions['right_shoulder'] = (body_center[0] + shoulder_width/2, shoulder_y, body_center[2])
    
    # Torso center
    torso_height = proportions['torso_height'] * head_size
    torso_center_y = shoulder_y - torso_height/2
    positions['torso_center'] = (body_center[0], torso_center_y, body_center[2])
    
    # Hips
    hip_y = shoulder_y - torso_height
    hip_width = proportions['hip_width'] * head_size
    positions['left_hip'] = (body_center[0] - hip_width/2, hip_y, body_center[2])
    positions['right_hip'] = (body_center[0] + hip_width/2, hip_y, body_center[2])
    
    # Hands (at arm length from shoulders)
    arm_length = proportions['arm_length'] * head_size
    positions['left_hand'] = (
        positions['left_shoulder'][0],
        positions['left_shoulder'][1] - arm_length,
        body_center[2]
    )
    positions['right_hand'] = (
        positions['right_shoulder'][0],
        positions['right_shoulder'][1] - arm_length,
        body_center[2]
    )
    
    # Feet (at leg length from hips)
    leg_length = proportions['leg_length'] * head_size
    positions['left_foot'] = (
        positions['left_hip'][0],
        positions['left_hip'][1] - leg_length,
        body_center[2]
    )
    positions['right_foot'] = (
        positions['right_hip'][0],
        positions['right_hip'][1] - leg_length,
        body_center[2]
    )
    
    return positions