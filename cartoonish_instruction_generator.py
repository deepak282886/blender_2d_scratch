"""
cartoonish_instruction_generator.py - Creative Cartoon Instruction Generator

Generates appealing, characterful geometry instructions that make smart use of
available primitives and modifiers to create cartoon-quality content.

Replaces boring geometric assembly with personality-driven creative choices.
"""

import random
import math
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass

@dataclass
class CartoonStyle:
    """Defines a cartoon style with its characteristics."""
    name: str
    base_shapes_preference: List[str]  # Preferred base shapes
    modifier_tendency: float  # 0.0-1.0, how much to modify shapes
    personality_traits: List[str]
    color_palette: List[str]
    line_style: str
    proportions: str  # 'exaggerated', 'balanced', 'minimalist'

# ============================================================================
# CARTOON STYLE DEFINITIONS
# ============================================================================

CARTOON_STYLES = {
    'bouncy_fun': CartoonStyle(
        name='Bouncy Fun',
        base_shapes_preference=['circle', 'ellipse', 'heart', 'star'],
        modifier_tendency=0.8,
        personality_traits=['friendly', 'energetic', 'playful'],
        color_palette=['bright_red', 'sunny_yellow', 'sky_blue', 'grass_green'],
        line_style='wobbly_style',
        proportions='exaggerated'
    ),
    
    'cozy_comfort': CartoonStyle(
        name='Cozy Comfort', 
        base_shapes_preference=['ellipse', 'rectangle', 'heart', 'egg_shape'],
        modifier_tendency=0.6,
        personality_traits=['warm', 'inviting', 'soft', 'homey'],
        color_palette=['warm_brown', 'cream', 'soft_red', 'golden_yellow'],
        line_style='sketchy_style',
        proportions='balanced'
    ),
    
    'magical_whimsy': CartoonStyle(
        name='Magical Whimsy',
        base_shapes_preference=['star', 'heart', 'spiral', 'bezier_curve'],
        modifier_tendency=0.9,
        personality_traits=['magical', 'dreamy', 'elegant', 'mysterious'],
        color_palette=['purple', 'gold', 'silver', 'deep_blue'],
        line_style='clean_vector_style',
        proportions='exaggerated'
    ),
    
    'chunky_friendly': CartoonStyle(
        name='Chunky Friendly',
        base_shapes_preference=['rectangle', 'ellipse', 'trapezoid'],
        modifier_tendency=0.7,
        personality_traits=['sturdy', 'reliable', 'approachable', 'strong'],
        color_palette=['earth_brown', 'forest_green', 'stone_gray', 'leather_tan'],
        line_style='corner_rounding',
        proportions='exaggerated'
    ),
    
    'rubber_hose': CartoonStyle(
        name='Rubber Hose',
        base_shapes_preference=['circle', 'ellipse', 'line', 'arc'],
        modifier_tendency=0.8,
        personality_traits=['flexible', 'bouncy', 'classic', 'animated'],
        color_palette=['classic_black', 'pure_white', 'accent_red'],
        line_style='wobbly_style',
        proportions='exaggerated'
    )
}

# ============================================================================
# CREATIVE OBJECT TEMPLATES
# ============================================================================

class CartoonInstructionGenerator:
    """Generates creative, appealing cartoon object instructions."""
    
    def __init__(self, style: str = 'bouncy_fun', creativity_level: float = 0.8):
        """
        Initialize generator with style and creativity level.
        
        Args:
            style: Name of cartoon style from CARTOON_STYLES
            creativity_level: 0.0-1.0, how creative/exaggerated to make objects
        """
        self.style = CARTOON_STYLES.get(style, CARTOON_STYLES['bouncy_fun'])
        self.creativity = creativity_level
        self.used_names = set()  # Track generated names to avoid duplicates
        
    def generate_furniture_instructions(self, furniture_type: str, 
                                      position: List[float] = None,
                                      scale: float = 1.0) -> List[Dict[str, Any]]:
        """Generate instructions for cartoon furniture."""
        
        if position is None:
            position = [0, 0, 0]
            
        furniture_generators = {
            'throne': self._generate_throne_instructions,
            'chair': self._generate_chair_instructions, 
            'table': self._generate_table_instructions,
            'bed': self._generate_bed_instructions,
            'bookshelf': self._generate_bookshelf_instructions,
            'lamp': self._generate_lamp_instructions,
            'couch': self._generate_couch_instructions,
            'desk': self._generate_desk_instructions
        }
        
        generator_func = furniture_generators.get(furniture_type, self._generate_generic_furniture)
        return generator_func(position, scale)
    
    def _generate_throne_instructions(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
        """Generate a majestic cartoon throne."""
        instructions = []
        
        # SEAT - Make it cushiony and inviting
        seat_shape = random.choice(['ellipse', 'heart', 'rectangle'])
        seat_instructions = {
            'name': self._generate_unique_name('throne_seat'),
            'base_shape': seat_shape,
            'dimensions': {
                'width': 2.2 * scale,
                'height': 0.4 * scale if seat_shape == 'rectangle' else 1.8 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.2 * scale},
                {'type': 'squash_stretch', 'x_scale': 1.1, 'y_scale': 1.3},  # Cushy
                {'type': self.style.line_style, 'roughness': 0.02} if 'style' in self.style.line_style else {'type': 'clean_vector_style'}
            ],
            'material': random.choice(['royal_velvet', 'golden_silk', 'deep_purple']),
            'position': [position[0], position[1], position[2]],
            'instances': 1
        }
        instructions.append(seat_instructions)
        
        # BACKREST - Tall and dramatic
        back_height = 4.0 * scale * (1 + self.creativity * 0.5)  # More creative = taller
        back_instructions = {
            'name': self._generate_unique_name('throne_back'),
            'base_shape': 'rectangle',
            'dimensions': {
                'width': 2.0 * scale,
                'height': back_height,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'taper', 'factor': 0.7, 'axis': 'y', 'direction': 'top'},  # Majestic taper
                {'type': 'corner_rounding', 'radius': 0.15 * scale},
                {'type': 'bend', 'angle': -0.1, 'axis': 'y', 'origin': 0.8}  # Slight backward lean
            ],
            'material': 'dark_mahogany',
            'position': [position[0], position[1] + back_height/2 + 0.2, position[2] - 0.3],
            'instances': 1
        }
        instructions.append(back_instructions)
        
        # DECORATIVE ELEMENTS - Stars or gems on the backrest
        decoration_shape = random.choice(['star', 'heart', 'circle'])
        decoration_count = random.randint(5, 12)
        
        decoration_instructions = {
            'name': self._generate_unique_name('throne_decorations'),
            'base_shape': decoration_shape,
            'dimensions': {
                'outer_radius': 0.08 * scale if decoration_shape == 'star' else 0.06 * scale,
                'inner_radius': 0.04 * scale if decoration_shape == 'star' else None,
                'points': 5 if decoration_shape == 'star' else None,
                'radius': 0.06 * scale if decoration_shape != 'star' else None,
                'size': 0.12 * scale if decoration_shape == 'heart' else None,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'clean_vector_style'},
                {'type': 'scale', 'factor': 1.0 + random.uniform(-0.2, 0.2)}  # Slight size variation
            ],
            'material': 'pure_gold',
            'position': position,
            'instances': decoration_count,
            'pattern': 'edge_distribution',
            'distribution_area': 'throne_back'
        }
        instructions.append(decoration_instructions)
        
        # ARMRESTS - Curved and elegant
        for side in ['left', 'right']:
            multiplier = -1 if side == 'left' else 1
            armrest_instructions = {
                'name': self._generate_unique_name(f'throne_armrest_{side}'),
                'base_shape': 'bezier_curve',
                'dimensions': {
                    'start': (multiplier * 1.1 * scale, 0.2 * scale, 0),
                    'control1': (multiplier * 1.3 * scale, 0.8 * scale, 0),
                    'control2': (multiplier * 1.0 * scale, 1.2 * scale, 0),
                    'end': (multiplier * 0.8 * scale, 1.5 * scale, 0),
                    'segments': 20
                },
                'modifiers': [
                    {'type': 'corner_rounding', 'radius': 0.05 * scale},
                    {'type': self.style.line_style, 'roughness': 0.01} if 'style' in self.style.line_style else {'type': 'clean_vector_style'}
                ],
                'material': 'dark_mahogany',
                'position': [position[0], position[1], position[2]],
                'instances': 1
            }
            instructions.append(armrest_instructions)
        
        return instructions
    
    def _generate_chair_instructions(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
        """Generate a friendly cartoon chair."""
        instructions = []
        
        # SEAT - Round and welcoming
        seat_instructions = {
            'name': self._generate_unique_name('chair_seat'),
            'base_shape': random.choice(['ellipse', 'circle', 'heart']),
            'dimensions': {
                'width': 1.2 * scale if 'ellipse' in str(random.choice(['ellipse', 'circle'])) else None,
                'height': 1.0 * scale if 'ellipse' in str(random.choice(['ellipse', 'circle'])) else None,
                'radius': 0.6 * scale if random.choice([True, False]) else None,
                'size': 1.0 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'squash_stretch', 'x_scale': 1.05, 'y_scale': 1.15},  # Slightly cushy
                {'type': 'corner_rounding', 'radius': 0.1 * scale},
                {'type': 'wobbly_style', 'frequency': 3.0, 'amplitude': 0.02} if self.creativity > 0.5 else {'type': 'clean_vector_style'}
            ],
            'material': random.choice(['cozy_fabric', 'warm_wood', 'soft_leather']),
            'position': [position[0], position[1] + 0.4 * scale, position[2]],
            'instances': 1
        }
        instructions.append(seat_instructions)
        
        # BACKREST - Friendly and supportive 
        back_height = 1.8 * scale
        back_instructions = {
            'name': self._generate_unique_name('chair_back'),
            'base_shape': 'ellipse',
            'dimensions': {
                'width': 1.0 * scale,
                'height': back_height,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'taper', 'factor': 0.8, 'axis': 'y', 'direction': 'top'},  # Slightly narrower at top
                {'type': 'corner_rounding', 'radius': 0.08 * scale},
                {'type': 'bend', 'angle': -0.05, 'axis': 'y'}  # Gentle backward curve
            ],
            'material': 'warm_wood',
            'position': [position[0], position[1] + 0.4 + back_height/2, position[2] - 0.3],
            'instances': 1
        }
        instructions.append(back_instructions)
        
        # LEGS - Chunky and stable
        leg_instructions = {
            'name': self._generate_unique_name('chair_legs'),
            'base_shape': 'rectangle',
            'dimensions': {
                'width': 0.12 * scale,
                'height': 0.8 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.03 * scale},
                {'type': 'taper', 'factor': 0.9, 'axis': 'y', 'direction': 'bottom'},  # Slightly tapered
                {'type': 'sketchy_style', 'roughness': 0.01} if self.creativity > 0.6 else {'type': 'clean_vector_style'}
            ],
            'material': 'warm_wood',
            'position': [position[0], position[1], position[2]],
            'instances': 4,
            'pattern': 'rectangular_corners',
            'spacing': 1.0 * scale
        }
        instructions.append(leg_instructions)
        
        return instructions
    
    def _generate_table_instructions(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
        """Generate a charming cartoon table."""
        instructions = []
        
        # TABLETOP - Organic and inviting
        top_shape = random.choice(['ellipse', 'rectangle', 'heart']) if self.creativity > 0.5 else 'rectangle'
        top_instructions = {
            'name': self._generate_unique_name('table_top'),
            'base_shape': top_shape,
            'dimensions': {
                'width': 3.0 * scale,
                'height': 2.2 * scale if top_shape == 'ellipse' else 0.12 * scale,
                'size': 2.5 * scale if top_shape == 'heart' else None,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.2 * scale},
                {'type': 'squash_stretch', 'y_scale': 0.8} if top_shape == 'rectangle' else {},
                {'type': 'edge_variation', 'amount': 0.03} if self.creativity > 0.7 else {'type': 'clean_vector_style'}
            ],
            'material': random.choice(['rich_oak', 'cherry_wood', 'pine']),
            'position': [position[0], position[1] + 1.5 * scale, position[2]],
            'instances': 1
        }
        instructions.append(top_instructions)
        
        # TABLE LEGS - Sturdy and characterful
        leg_style = random.choice(['straight', 'curved', 'chunky'])
        
        if leg_style == 'curved':
            # Create curved legs using bezier curves
            for i in range(4):
                angle = (i / 4) * 2 * math.pi
                x_offset = math.cos(angle) * 1.2 * scale
                y_offset = math.sin(angle) * 0.9 * scale
                
                leg_instructions = {
                    'name': self._generate_unique_name(f'table_leg_{i}'),
                    'base_shape': 'bezier_curve',
                    'dimensions': {
                        'start': (x_offset, 1.5 * scale, 0),
                        'control1': (x_offset * 1.2, 1.0 * scale, 0),
                        'control2': (x_offset * 0.8, 0.5 * scale, 0),
                        'end': (x_offset, 0, 0),
                        'segments': 16
                    },
                    'modifiers': [
                        {'type': 'corner_rounding', 'radius': 0.02 * scale},
                        {'type': 'wobbly_style', 'frequency': 2.0, 'amplitude': 0.01} if self.creativity > 0.6 else {}
                    ],
                    'material': 'rich_oak',
                    'position': [position[0], position[1], position[2]],
                    'instances': 1
                }
                instructions.append(leg_instructions)
        else:
            # Straight or chunky legs
            leg_thickness = 0.15 * scale if leg_style == 'chunky' else 0.1 * scale
            leg_instructions = {
                'name': self._generate_unique_name('table_legs'),
                'base_shape': 'rectangle',
                'dimensions': {
                    'width': leg_thickness,
                    'height': 1.5 * scale,
                    'center': (0, 0, 0)
                },
                'modifiers': [
                    {'type': 'corner_rounding', 'radius': leg_thickness * 0.3},
                    {'type': 'taper', 'factor': 0.85, 'axis': 'y', 'direction': 'bottom'} if leg_style == 'chunky' else {},
                    {'type': 'sketchy_style', 'roughness': 0.015} if self.creativity > 0.5 else {'type': 'clean_vector_style'}
                ],
                'material': 'rich_oak',
                'position': [position[0], position[1] + 0.75 * scale, position[2]],
                'instances': 4,
                'pattern': 'rectangular_corners',
                'spacing': 2.4 * scale
            }
            instructions.append(leg_instructions)
        
        return instructions
    
    def _generate_lamp_instructions(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
        """Generate a whimsical cartoon lamp."""
        instructions = []
        
        # LAMPSHADE - Organic and glowing
        shade_shape = random.choice(['ellipse', 'trapezoid', 'heart'])
        shade_instructions = {
            'name': self._generate_unique_name('lamp_shade'),
            'base_shape': shade_shape,
            'dimensions': {
                'width': 1.5 * scale if shade_shape == 'ellipse' else None,
                'height': 1.0 * scale if shade_shape == 'ellipse' else None,
                'bottom_width': 1.6 * scale if shade_shape == 'trapezoid' else None,
                'top_width': 1.0 * scale if shade_shape == 'trapezoid' else None,
                'size': 1.2 * scale if shade_shape == 'heart' else None,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'squash_stretch', 'y_scale': 0.8},  # Slightly flattened
                {'type': 'corner_rounding', 'radius': 0.08 * scale},
                {'type': 'wobbly_style', 'frequency': 4.0, 'amplitude': 0.02} if self.creativity > 0.7 else {'type': 'clean_vector_style'}
            ],
            'material': random.choice(['warm_fabric', 'paper', 'silk']),
            'position': [position[0], position[1] + 2.0 * scale, position[2]],
            'instances': 1
        }
        instructions.append(shade_instructions)
        
        # LAMP STEM - Elegant curve
        stem_instructions = {
            'name': self._generate_unique_name('lamp_stem'),
            'base_shape': 'bezier_curve' if self.creativity > 0.4 else 'line',
            'dimensions': {
                'start': (0, 0, 0),
                'control1': (0.2 * scale, 0.6 * scale, 0) if self.creativity > 0.4 else None,
                'control2': (-0.1 * scale, 1.2 * scale, 0) if self.creativity > 0.4 else None,
                'end': (0, 1.8 * scale, 0),
                'segments': 20
            },
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.02 * scale},
                {'type': 'clean_vector_style'}
            ],
            'material': random.choice(['brass', 'silver', 'dark_metal']),
            'position': [position[0], position[1], position[2]],
            'instances': 1
        }
        instructions.append(stem_instructions)
        
        # LAMP BASE - Stable and decorative
        base_shape = random.choice(['circle', 'ellipse', 'star'])
        base_instructions = {
            'name': self._generate_unique_name('lamp_base'),
            'base_shape': base_shape,
            'dimensions': {
                'radius': 0.4 * scale if base_shape == 'circle' else None,
                'width': 0.9 * scale if base_shape == 'ellipse' else None,
                'height': 0.6 * scale if base_shape == 'ellipse' else None,
                'outer_radius': 0.5 * scale if base_shape == 'star' else None,
                'inner_radius': 0.25 * scale if base_shape == 'star' else None,
                'points': 6 if base_shape == 'star' else None,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'squash_stretch', 'y_scale': 0.7},  # Flattened base
                {'type': 'corner_rounding', 'radius': 0.05 * scale},
                {'type': 'edge_variation', 'amount': 0.02} if self.creativity > 0.6 else {'type': 'clean_vector_style'}
            ],
            'material': random.choice(['brass', 'marble', 'ceramic']),
            'position': [position[0], position[1], position[2]],
            'instances': 1
        }
        instructions.append(base_instructions)
        
        return instructions
    
    def _generate_generic_furniture(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
        """Generate generic appealing furniture when specific type not found."""
        # Default to a simple but charming object
        return self._generate_chair_instructions(position, scale)
    
    def generate_character_instructions(self, character_type: str = 'friendly_person',
                                      position: List[float] = None,
                                      scale: float = 1.0) -> List[Dict[str, Any]]:
        """Generate instructions for cartoon characters."""
        if position is None:
            position = [0, 0, 0]
            
        instructions = []
        
        # HEAD - Always the most important part
        head_style = random.choice(['circle', 'oval_vertical', 'heart', 'egg_up'])
        head_instructions = {
            'name': self._generate_unique_name('character_head'),
            'base_shape': f'head_{head_style}',
            'dimensions': {
                'radius': 1.0 * scale if 'circle' in head_style else None,
                'width': 1.6 * scale if 'oval' in head_style else None,
                'height': 2.0 * scale if 'oval' in head_style else None,
                'size': 1.5 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'squash_stretch', 'x_scale': 1.0, 'y_scale': 1.1},  # Slightly elongated
                {'type': self.style.line_style, 'roughness': 0.01} if 'style' in self.style.line_style else {'type': 'clean_vector_style'}
            ],
            'material': 'skin_tone',
            'position': [position[0], position[1] + 4.0 * scale, position[2]],
            'instances': 1
        }
        instructions.append(head_instructions)
        
        # EYES - Big and expressive
        eye_instructions = {
            'name': self._generate_unique_name('character_eyes'),
            'base_shape': 'eye_circle',
            'dimensions': {
                'size': 0.25 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'squash_stretch', 'x_scale': 1.2, 'y_scale': 1.1},  # Wide cartoon eyes
                {'type': 'clean_vector_style'}
            ],
            'material': 'eye_white',
            'position': [position[0], position[1] + 4.2 * scale, position[2]],
            'instances': 2,
            'pattern': 'horizontal_pair',
            'spacing': 0.6 * scale
        }
        instructions.append(eye_instructions)
        
        # MOUTH - Friendly smile
        mouth_instructions = {
            'name': self._generate_unique_name('character_mouth'),
            'base_shape': 'mouth_smile',
            'dimensions': {
                'width': 0.4 * scale,
                'curve_height': 0.1 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'clean_vector_style'}
            ],
            'material': 'mouth_color',
            'position': [position[0], position[1] + 3.5 * scale, position[2]],
            'instances': 1
        }
        instructions.append(mouth_instructions)
        
        # BODY - Simple but appealing
        body_instructions = {
            'name': self._generate_unique_name('character_body'),
            'base_shape': 'torso_oval',
            'dimensions': {
                'width': 1.2 * scale,
                'height': 2.0 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.1 * scale},
                {'type': 'squash_stretch', 'x_scale': 1.0, 'y_scale': 1.1}
            ],
            'material': 'clothing_color',
            'position': [position[0], position[1] + 1.5 * scale, position[2]],
            'instances': 1
        }
        instructions.append(body_instructions)
        
        return instructions
    
    def generate_scene_props(self, scene_type: str = 'cozy_room',
                           count: int = 5, scale: float = 1.0) -> List[Dict[str, Any]]:
        """Generate a collection of props for a scene."""
        all_instructions = []
        
        prop_types = {
            'cozy_room': ['lamp', 'chair', 'table', 'bookshelf'],
            'royal_court': ['throne', 'table', 'lamp'],
            'cafe': ['chair', 'table', 'lamp'],
            'bedroom': ['bed', 'lamp', 'chair'],
            'office': ['desk', 'chair', 'lamp']
        }
        
        available_props = prop_types.get(scene_type, ['chair', 'table', 'lamp'])
        
        for i in range(count):
            prop_type = random.choice(available_props)
            
            # Spread objects across scene
            spacing = 6.0 * scale
            x_pos = (i - count//2) * spacing
            y_pos = random.uniform(-1.0, 1.0) * scale  # Small Y variation
            position = [x_pos, y_pos, 0]
            
            prop_instructions = self.generate_furniture_instructions(
                prop_type, position, scale * random.uniform(0.8, 1.2)
            )
            all_instructions.extend(prop_instructions)
        
        return all_instructions
    
    def _generate_unique_name(self, base_name: str) -> str:
        """Generate unique name to avoid duplicates."""
        counter = 1
        candidate = base_name
        
        while candidate in self.used_names:
            candidate = f"{base_name}_{counter}"
            counter += 1
        
        self.used_names.add(candidate)
        return candidate

# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def generate_cartoon_scene(scene_type: str = 'cozy_room', 
                          style: str = 'bouncy_fun',
                          object_count: int = 5,
                          creativity_level: float = 0.8) -> List[Dict[str, Any]]:
    """
    Generate complete cartoon scene with appealing objects.
    
    Args:
        scene_type: 'cozy_room', 'royal_court', 'cafe', 'bedroom', 'office'
        style: Cartoon style from CARTOON_STYLES
        object_count: Number of objects to generate
        creativity_level: 0.0-1.0, how creative/exaggerated to make objects
    
    Returns:
        List of geometry instructions for the entire scene
    """
    generator = CartoonInstructionGenerator(style, creativity_level)
    return generator.generate_scene_props(scene_type, object_count)

def generate_single_cartoon_object(object_type: str,
                                  style: str = 'bouncy_fun', 
                                  creativity_level: float = 0.8,
                                  position: List[float] = None,
                                  scale: float = 1.0) -> List[Dict[str, Any]]:
    """
    Generate a single cartoon object with appealing characteristics.
    
    Args:
        object_type: 'throne', 'chair', 'table', 'lamp', etc.
        style: Cartoon style from CARTOON_STYLES
        creativity_level: 0.0-1.0, how creative/exaggerated to make it
        position: [x, y, z] position in scene
        scale: Size multiplier
        
    Returns:
        List of geometry instructions for the object
    """
    if position is None:
        position = [0, 0, 0]
        
    generator = CartoonInstructionGenerator(style, creativity_level)
    return generator.generate_furniture_instructions(object_type, position, scale)

def generate_cartoon_character(character_type: str = 'friendly_person',
                              style: str = 'bouncy_fun',
                              creativity_level: float = 0.8,
                              position: List[float] = None,
                              scale: float = 1.0) -> List[Dict[str, Any]]:
    """
    Generate cartoon character instructions.
    
    Args:
        character_type: Type of character to create
        style: Cartoon style from CARTOON_STYLES  
        creativity_level: 0.0-1.0, how stylized to make the character
        position: [x, y, z] position in scene
        scale: Size multiplier
        
    Returns:
        List of geometry instructions for the character
    """
    if position is None:
        position = [0, 0, 0]
        
    generator = CartoonInstructionGenerator(style, creativity_level)
    return generator.generate_character_instructions(character_type, position, scale)

# ============================================================================
# ADDITIONAL FURNITURE GENERATORS
# ============================================================================

def _generate_bed_instructions(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
    """Generate a cozy cartoon bed."""
    instructions = []
    
    # BED FRAME - Rounded and inviting
    frame_instructions = {
        'name': self._generate_unique_name('bed_frame'),
        'base_shape': 'rectangle',
        'dimensions': {
            'width': 3.0 * scale,
            'height': 0.3 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'corner_rounding', 'radius': 0.15 * scale},
            {'type': 'squash_stretch', 'x_scale': 1.0, 'y_scale': 1.2}
        ],
        'material': 'warm_wood',
        'position': [position[0], position[1] + 0.4 * scale, position[2]],
        'instances': 1
    }
    instructions.append(frame_instructions)
    
    # MATTRESS - Soft and puffy
    mattress_instructions = {
        'name': self._generate_unique_name('bed_mattress'),
        'base_shape': 'ellipse',
        'dimensions': {
            'width': 2.8 * scale,
            'height': 1.8 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'squash_stretch', 'x_scale': 1.0, 'y_scale': 1.3},  # Puffy
            {'type': 'corner_rounding', 'radius': 0.2 * scale},
            {'type': 'wobbly_style', 'frequency': 2.0, 'amplitude': 0.03} if self.creativity > 0.5 else {'type': 'clean_vector_style'}
        ],
        'material': 'soft_fabric',
        'position': [position[0], position[1] + 0.8 * scale, position[2]],
        'instances': 1
    }
    instructions.append(mattress_instructions)
    
    # PILLOWS - Fluffy and comfortable
    pillow_instructions = {
        'name': self._generate_unique_name('bed_pillows'),
        'base_shape': 'ellipse',
        'dimensions': {
            'width': 0.8 * scale,
            'height': 0.6 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'squash_stretch', 'x_scale': 1.1, 'y_scale': 1.4},  # Extra puffy
            {'type': 'corner_rounding', 'radius': 0.2 * scale},
            {'type': 'wobbly_style', 'frequency': 3.0, 'amplitude': 0.04} if self.creativity > 0.6 else {'type': 'clean_vector_style'}
        ],
        'material': 'pillow_fabric',
        'position': [position[0], position[1] + 1.2 * scale, position[2] + 0.8 * scale],
        'instances': 2,
        'pattern': 'horizontal_pair',
        'spacing': 1.0 * scale
    }
    instructions.append(pillow_instructions)
    
    return instructions

def _generate_bookshelf_instructions(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
    """Generate a charming cartoon bookshelf."""
    instructions = []
    
    # SHELF FRAME - Tall and sturdy
    frame_instructions = {
        'name': self._generate_unique_name('bookshelf_frame'),
        'base_shape': 'rectangle',
        'dimensions': {
            'width': 1.8 * scale,
            'height': 4.0 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'corner_rounding', 'radius': 0.08 * scale},
            {'type': 'taper', 'factor': 0.95, 'axis': 'y', 'direction': 'top'},  # Slight taper
            {'type': 'sketchy_style', 'roughness': 0.015} if self.creativity > 0.5 else {'type': 'clean_vector_style'}
        ],
        'material': 'rich_oak',
        'position': [position[0], position[1] + 2.0 * scale, position[2]],
        'instances': 1
    }
    instructions.append(frame_instructions)
    
    # SHELF DIVIDERS - Horizontal divisions
    shelf_count = 4
    for i in range(shelf_count):
        shelf_y = position[1] + 0.8 * scale + (i * 0.8 * scale)
        shelf_instructions = {
            'name': self._generate_unique_name(f'bookshelf_shelf_{i}'),
            'base_shape': 'rectangle',
            'dimensions': {
                'width': 1.6 * scale,
                'height': 0.08 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.02 * scale},
                {'type': 'edge_variation', 'amount': 0.01} if self.creativity > 0.6 else {'type': 'clean_vector_style'}
            ],
            'material': 'rich_oak',
            'position': [position[0], shelf_y, position[2]],
            'instances': 1
        }
        instructions.append(shelf_instructions)
    
    # BOOKS - Colorful and varied
    book_instructions = {
        'name': self._generate_unique_name('bookshelf_books'),
        'base_shape': 'rectangle',
        'dimensions': {
            'width': 0.08 * scale,
            'height': random.uniform(0.4, 0.7) * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'corner_rounding', 'radius': 0.01 * scale},
            {'type': 'scale', 'factor': random.uniform(0.8, 1.2)},  # Size variation
            {'type': 'taper', 'factor': random.uniform(0.9, 1.1), 'axis': 'y'} if self.creativity > 0.4 else {}
        ],
        'material': random.choice(['book_red', 'book_blue', 'book_green', 'book_brown']),
        'position': position,
        'instances': random.randint(20, 35),
        'pattern': 'shelf_distribution',
        'shelf_count': shelf_count
    }
    instructions.append(book_instructions)
    
    return instructions

def _generate_couch_instructions(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
    """Generate a comfortable cartoon couch."""
    instructions = []
    
    # COUCH BASE - Long and comfortable
    base_instructions = {
        'name': self._generate_unique_name('couch_base'),
        'base_shape': 'rectangle',
        'dimensions': {
            'width': 4.0 * scale,
            'height': 0.6 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'corner_rounding', 'radius': 0.3 * scale},
            {'type': 'squash_stretch', 'x_scale': 1.0, 'y_scale': 1.2},  # Cushy
            {'type': 'wobbly_style', 'frequency': 1.5, 'amplitude': 0.02} if self.creativity > 0.5 else {'type': 'clean_vector_style'}
        ],
        'material': 'couch_fabric',
        'position': [position[0], position[1] + 0.6 * scale, position[2]],
        'instances': 1
    }
    instructions.append(base_instructions)
    
    # COUCH BACK - Tall and supportive
    back_instructions = {
        'name': self._generate_unique_name('couch_back'),
        'base_shape': 'rectangle',
        'dimensions': {
            'width': 4.0 * scale,
            'height': 1.8 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'corner_rounding', 'radius': 0.2 * scale},
            {'type': 'bend', 'angle': -0.05, 'axis': 'y'},  # Slight backward lean
            {'type': 'squash_stretch', 'x_scale': 1.0, 'y_scale': 1.1}
        ],
        'material': 'couch_fabric',
        'position': [position[0], position[1] + 1.5 * scale, position[2] - 0.4 * scale],
        'instances': 1
    }
    instructions.append(back_instructions)
    
    # COUCH ARMS - Comfortable side rests
    for side in ['left', 'right']:
        multiplier = -1 if side == 'left' else 1
        arm_instructions = {
            'name': self._generate_unique_name(f'couch_arm_{side}'),
            'base_shape': 'ellipse',
            'dimensions': {
                'width': 0.8 * scale,
                'height': 1.4 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'squash_stretch', 'x_scale': 1.2, 'y_scale': 1.0},
                {'type': 'corner_rounding', 'radius': 0.15 * scale}
            ],
            'material': 'couch_fabric',
            'position': [position[0] + multiplier * 2.2 * scale, position[1] + 1.2 * scale, position[2]],
            'instances': 1
        }
        instructions.append(arm_instructions)
    
    # COUCH CUSHIONS - Individual soft cushions
    cushion_instructions = {
        'name': self._generate_unique_name('couch_cushions'),
        'base_shape': 'ellipse',
        'dimensions': {
            'width': 1.2 * scale,
            'height': 1.0 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'squash_stretch', 'x_scale': 1.0, 'y_scale': 1.3},  # Puffy cushions
            {'type': 'corner_rounding', 'radius': 0.2 * scale},
            {'type': 'wobbly_style', 'frequency': 3.0, 'amplitude': 0.03} if self.creativity > 0.6 else {'type': 'clean_vector_style'}
        ],
        'material': 'cushion_fabric',
        'position': [position[0], position[1] + 1.0 * scale, position[2] + 0.2 * scale],
        'instances': 3,
        'pattern': 'linear',
        'spacing': 1.3 * scale
    }
    instructions.append(cushion_instructions)
    
    return instructions

def _generate_desk_instructions(self, position: List[float], scale: float) -> List[Dict[str, Any]]:
    """Generate a functional cartoon desk."""
    instructions = []
    
    # DESK TOP - Wide workspace
    top_instructions = {
        'name': self._generate_unique_name('desk_top'),
        'base_shape': 'rectangle',
        'dimensions': {
            'width': 3.5 * scale,
            'height': 0.12 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'corner_rounding', 'radius': 0.1 * scale},
            {'type': 'edge_variation', 'amount': 0.02} if self.creativity > 0.5 else {'type': 'clean_vector_style'}
        ],
        'material': 'desk_wood',
        'position': [position[0], position[1] + 1.4 * scale, position[2]],
        'instances': 1
    }
    instructions.append(top_instructions)
    
    # DESK LEGS - Study support
    leg_instructions = {
        'name': self._generate_unique_name('desk_legs'),
        'base_shape': 'rectangle',
        'dimensions': {
            'width': 0.12 * scale,
            'height': 1.4 * scale,
            'center': (0, 0, 0)
        },
        'modifiers': [
            {'type': 'corner_rounding', 'radius': 0.02 * scale},
            {'type': 'taper', 'factor': 0.9, 'axis': 'y', 'direction': 'bottom'}
        ],
        'material': 'desk_wood',
        'position': [position[0], position[1] + 0.7 * scale, position[2]],
        'instances': 4,
        'pattern': 'rectangular_corners',
        'spacing': 3.0 * scale
    }
    instructions.append(leg_instructions)
    
    # DESK DRAWERS - Storage compartments
    drawer_count = 3
    for i in range(drawer_count):
        drawer_x = position[0] - 1.2 * scale + (i * 0.8 * scale)
        drawer_instructions = {
            'name': self._generate_unique_name(f'desk_drawer_{i}'),
            'base_shape': 'rectangle',
            'dimensions': {
                'width': 0.7 * scale,
                'height': 0.3 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'corner_rounding', 'radius': 0.03 * scale},
                {'type': 'edge_variation', 'amount': 0.01} if self.creativity > 0.6 else {'type': 'clean_vector_style'}
            ],
            'material': 'desk_wood',
            'position': [drawer_x, position[1] + 1.0 * scale, position[2] + 0.3 * scale],
            'instances': 1
        }
        instructions.append(drawer_instructions)
        
        # DRAWER HANDLES - Small functional details
        handle_instructions = {
            'name': self._generate_unique_name(f'desk_handle_{i}'),
            'base_shape': 'circle',
            'dimensions': {
                'radius': 0.02 * scale,
                'center': (0, 0, 0)
            },
            'modifiers': [
                {'type': 'clean_vector_style'}
            ],
            'material': 'metal_brass',
            'position': [drawer_x, position[1] + 1.0 * scale, position[2] + 0.5 * scale],
            'instances': 1
        }
        instructions.append(handle_instructions)
    
    return instructions

# Add these methods to the CartoonInstructionGenerator class
CartoonInstructionGenerator._generate_bed_instructions = _generate_bed_instructions
CartoonInstructionGenerator._generate_bookshelf_instructions = _generate_bookshelf_instructions
CartoonInstructionGenerator._generate_couch_instructions = _generate_couch_instructions
CartoonInstructionGenerator._generate_desk_instructions = _generate_desk_instructions

# ============================================================================
# EXAMPLE USAGE AND TESTING
# ============================================================================

if __name__ == "__main__":
    # Example 1: Generate a single cartoon throne
    print("=== CARTOON THRONE EXAMPLE ===")
    throne_instructions = generate_single_cartoon_object(
        'throne', 
        style='magical_whimsy', 
        creativity_level=0.9,
        position=[0, 0, 0],
        scale=1.0
    )
    
    for instruction in throne_instructions:
        print(f"Component: {instruction['name']}")
        print(f"  Shape: {instruction['base_shape']}")
        print(f"  Material: {instruction['material']}")
        print(f"  Modifiers: {len(instruction.get('modifiers', []))}")
        print()
    
    # Example 2: Generate a cozy room scene
    print("=== COZY ROOM SCENE EXAMPLE ===")
    room_scene = generate_cartoon_scene(
        scene_type='cozy_room',
        style='cozy_comfort',
        object_count=4,
        creativity_level=0.7
    )
    
    print(f"Generated {len(room_scene)} components for cozy room:")
    for instruction in room_scene[:10]:  # Show first 10
        print(f"  - {instruction['name']} ({instruction['base_shape']})")
    
    # Example 3: Generate a cartoon character
    print("=== CARTOON CHARACTER EXAMPLE ===")
    character_instructions = generate_cartoon_character(
        character_type='friendly_person',
        style='bouncy_fun', 
        creativity_level=0.8,
        scale=1.2
    )
    
    print(f"Generated {len(character_instructions)} components for character:")
    for instruction in character_instructions:
        print(f"  - {instruction['name']} ({instruction['base_shape']})")
    
    print("\n=== AVAILABLE STYLES ===")
    for style_name, style_obj in CARTOON_STYLES.items():
        print(f"{style_name}: {style_obj.personality_traits}")
    
    print("\n🎨 Ready to create appealing cartoon content!")
    print("   Use this generator instead of basic geometric instructions!")
    print("   Your primitives and modifiers will finally be used creatively!")