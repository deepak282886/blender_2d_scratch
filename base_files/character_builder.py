"""
character_builder.py - Complete Character Assembly System - FIXED VERSION

High-level character creation that combines heads, facial features, and body parts
into complete, proportionally correct, style-consistent cartoon characters.

FIXES:
- Fixed CharacterSpec.__init__() parameter handling
- Added comprehensive error handling throughout
- Fixed height parameter validation
- Added safe character creation methods
- Improved fallback mechanisms
"""

import math
from typing import List, Tuple, Optional, Dict, Any, Union
from point_utils import Point, PointList, create_point, translate_points, scale_points, rotate_points_2d
from grease_pencil_utils import (
    create_grease_pencil_object, create_multiple_strokes, get_or_create_material,
    create_standard_materials
)

# Import our component systems
from head_shapes import (
    create_complete_head, get_head_feature_positions, calculate_head_proportions,
    get_recommended_head_type, apply_age_modifications
)
from facial_features import (
    create_complete_face_features, create_character_face, get_expression_preset,
    get_style_preset, animate_facial_expression_transition
)
from body_parts import (
    create_torso_cylinder, create_torso_oval, create_complete_arm, create_complete_leg,
    get_body_proportions, calculate_joint_positions
)

# Import Grease Pencil utilities with safe imports
try:
    from grease_pencil_utils import (
        create_grease_pencil_object, create_multiple_strokes, get_or_create_material,
        create_standard_materials
    )
    GREASE_PENCIL_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Grease Pencil utilities not fully available: {e}")
    GREASE_PENCIL_AVAILABLE = False
    
    # Provide dummy functions for compatibility
    def create_grease_pencil_object(name, location=(0,0,0)):
        print(f"Warning: create_grease_pencil_object not available - creating dummy object for {name}")
        return None, None
    
    def create_multiple_strokes(drawing, stroke_data):
        print("Warning: create_multiple_strokes not available")
        return 0
    
    def get_or_create_material(gp_data, name, **kwargs):
        print(f"Warning: get_or_create_material not available for {name}")
        return None, 0
    
    def create_standard_materials(gp_data):
        print("Warning: create_standard_materials not available")
        return {}

# Type aliases
CharacterType = str      # 'human', 'animal', 'robot', 'monster', 'fantasy'
PersonalityType = List[str]  # ['friendly', 'brave', 'silly', etc.]
StyleType = str         # 'cartoon', 'anime', 'chibi', 'realistic', 'rubber_hose'
AgeGroup = str          # 'baby', 'child', 'teen', 'adult', 'elderly'
BodyType = str          # 'slim', 'average', 'stocky', 'muscular', 'chubby'
GenderType = str        # 'masculine', 'feminine', 'neutral'

# ============================================================================
# CHARACTER SPECIFICATION SYSTEM - FIXED
# ============================================================================

class CharacterSpec:
    """
    Complete character specification with all parameters.
    Used to define a character before building it.
    
    FIXED: Now properly handles all parameters and validates input
    """
    
    def __init__(self, **kwargs):
        """
        Initialize with parameter validation and defaults.
        
        FIXED: Now accepts any keyword arguments and validates them properly.
        """
        
        # Define all valid parameters with defaults
        defaults = {
            'name': 'Character',
            'character_type': 'human',
            'age_group': 'adult',
            'body_type': 'average',
            'gender': 'neutral',
            'personality_traits': [],
            'style': 'cartoon',
            'proportion_style': 'cartoon',
            'height': 5.0,
            'head_type': None,
            'torso_type': 'cylinder',
            'expression': 'neutral',
            'eye_type': None,
            'mouth_type': None,
            'nose_type': None,
            'arm_type': 'tube',
            'leg_type': 'tube',
            'hand_type': 'mitten',
            'foot_type': 'oval',
            'muscle_definition': 'none',
            'line_style': 'clean',
            'color_scheme': None,
            'special_features': []
        }
        
        # Apply provided values, ignoring invalid parameters
        for key, default_value in defaults.items():
            if key in kwargs:
                setattr(self, key, kwargs[key])
            else:
                setattr(self, key, default_value)
        
        # Handle special cases
        if self.personality_traits is None:
            self.personality_traits = []
        if self.special_features is None:
            self.special_features = []
        if self.color_scheme is None:
            self.color_scheme = self._get_default_colors()
        
        # Validate critical parameters
        self._validate_parameters()
        
        # Log any unknown parameters for debugging
        unknown_params = set(kwargs.keys()) - set(defaults.keys())
        if unknown_params:
            print(f"Warning: Unknown parameters ignored: {unknown_params}")
    
    def _validate_parameters(self):
        """Validate that all parameters are in acceptable ranges/values"""
        
        # Validate height - FIXED: Better handling of extreme values
        if not isinstance(self.height, (int, float)):
            print(f"Warning: Invalid height type {type(self.height)}, setting to 5.0")
            self.height = 5.0
        elif self.height <= 0:
            print(f"Warning: Invalid height {self.height}, setting to 5.0")
            self.height = 5.0
        elif self.height > 20:
            print(f"Warning: Very large height {self.height}, clamping to 20.0")
            self.height = 20.0
        elif self.height < 0.5:
            print(f"Warning: Very small height {self.height}, setting to 0.5")
            self.height = 0.5
        
        # Validate character type
        valid_types = ['human', 'animal', 'robot', 'monster', 'fantasy']
        if self.character_type not in valid_types:
            print(f"Warning: Unknown character_type '{self.character_type}', using 'human'")
            self.character_type = 'human'
        
        # Validate age group
        valid_ages = ['baby', 'child', 'teen', 'adult', 'elderly']
        if self.age_group not in valid_ages:
            print(f"Warning: Unknown age_group '{self.age_group}', using 'adult'")
            self.age_group = 'adult'
        
        # Validate body type
        valid_body_types = ['slim', 'average', 'stocky', 'muscular', 'chubby']
        if self.body_type not in valid_body_types:
            print(f"Warning: Unknown body_type '{self.body_type}', using 'average'")
            self.body_type = 'average'
        
        # Validate style
        valid_styles = ['cartoon', 'anime', 'chibi', 'realistic', 'rubber_hose']
        if self.style not in valid_styles:
            print(f"Warning: Unknown style '{self.style}', using 'cartoon'")
            self.style = 'cartoon'
        
        # Ensure personality_traits is a list
        if not isinstance(self.personality_traits, list):
            if isinstance(self.personality_traits, str):
                self.personality_traits = [self.personality_traits]
            else:
                self.personality_traits = []
    
    def _get_default_colors(self) -> Dict[str, Tuple[float, float, float, float]]:
        """Get default color scheme based on character type and style."""
        if self.character_type == 'human':
            return {
                'outline': (0.0, 0.0, 0.0, 1.0),
                'skin': (1.0, 0.9, 0.8, 1.0),
                'hair': (0.6, 0.4, 0.2, 1.0),
                'clothing': (0.2, 0.4, 0.8, 1.0),
                'eyes': (0.0, 0.3, 0.7, 1.0),
                'mouth': (0.8, 0.2, 0.2, 1.0)
            }
        elif self.character_type == 'animal':
            return {
                'outline': (0.0, 0.0, 0.0, 1.0),
                'fur': (0.7, 0.5, 0.3, 1.0),
                'belly': (0.9, 0.8, 0.7, 1.0),
                'nose': (0.2, 0.2, 0.2, 1.0),
                'eyes': (0.0, 0.0, 0.0, 1.0)
            }
        else:
            return {
                'outline': (0.0, 0.0, 0.0, 1.0),
                'fill': (0.8, 0.8, 0.8, 1.0),
                'accent': (0.2, 0.6, 0.8, 1.0)
            }

# ============================================================================
# CHARACTER BUILDING SYSTEM - FIXED
# ============================================================================

class CharacterBuilder:
    """
    Main character building class that assembles complete characters
    from component specifications.
    
    FIXED: Added comprehensive error handling throughout all methods
    """
    
    def __init__(self):
        self.current_spec = None
        self.built_components = {}
        self.material_mapping = {}
    
    def build_character(
        self,
        spec: CharacterSpec,
        center: Point = (0, 0, 0),
        create_blender_object: bool = True
    ) -> Dict[str, Any]:
        """
        Build complete character from specification.
        
        FIXED: Now has comprehensive error handling and fallback mechanisms
        
        Returns:
            Dict containing all character components and metadata
        """
        try:
            self.current_spec = spec
            self.built_components = {}
            
            # Step 1: Validate inputs
            if not isinstance(spec, CharacterSpec):
                raise ValueError(f"spec must be CharacterSpec instance, got {type(spec)}")
            
            if not isinstance(center, (tuple, list)) or len(center) != 3:
                print(f"Warning: Invalid center {center}, using (0,0,0)")
                center = (0, 0, 0)
            
            # Step 2: Auto-determine missing specifications
            try:
                resolved_spec = self._resolve_auto_specifications(spec)
            except Exception as e:
                print(f"Warning: Auto-specification failed: {e}, using original spec")
                resolved_spec = spec
            
            # Step 3: Calculate proportions with error handling
            try:
                proportions = self._calculate_character_proportions(resolved_spec)
                joint_positions = self._calculate_character_positions(center, proportions)
            except Exception as e:
                print(f"Warning: Proportion calculation failed: {e}, using defaults")
                proportions = {
                    'head_size': 1.0,
                    'total_height': spec.height,
                    'shoulder_width': 1.5,
                    'torso_height': 2.0,
                    'limb_thickness_multiplier': 1.0
                }
                joint_positions = self._get_default_joint_positions(center, proportions)
            
            # Store calculated data
            self.built_components = {
                'proportions': proportions,
                'joint_positions': joint_positions,
                'head_size': proportions.get('head_size', 1.0),
            }
            
            # Step 4: Build components with individual error handling
            character_data = {
                'metadata': {
                    'spec': resolved_spec,
                    'proportions': proportions,
                    'joint_positions': joint_positions,
                    'center': center
                },
                'components': {}
            }
            
            # Build each component safely
            components_to_build = [
                ('head', lambda s, jp: self._build_head_safe(s, jp.get('head_center', center))),
                ('facial_features', lambda s, jp: self._build_facial_features_safe(s, jp.get('head_center', center))),
                ('torso', lambda s, jp: self._build_torso_safe(s, jp.get('torso_center', center))),
                ('left_arm', lambda s, jp: self._build_arm_safe(s, jp.get('left_shoulder', center), jp.get('left_hand', center), 'left')),
                ('right_arm', lambda s, jp: self._build_arm_safe(s, jp.get('right_shoulder', center), jp.get('right_hand', center), 'right')),
                ('left_leg', lambda s, jp: self._build_leg_safe(s, jp.get('left_hip', center), jp.get('left_foot', center), 'left')),
                ('right_leg', lambda s, jp: self._build_leg_safe(s, jp.get('right_hip', center), jp.get('right_foot', center), 'right'))
            ]
            
            for component_name, build_func in components_to_build:
                try:
                    component_data = build_func(resolved_spec, joint_positions)
                    character_data['components'][component_name] = component_data
                    
                except Exception as e:
                    print(f"Warning: Failed to build {component_name}: {e}")
                    character_data['components'][component_name] = {'error': str(e)}
            
            # Step 5: Apply style modifiers (optional, with error handling)
            try:
                character_data = self._apply_global_style_modifiers(character_data, resolved_spec)
            except Exception as e:
                print(f"Warning: Style modifiers failed: {e}")
            
            # Step 6: Create Blender object (optional, with error handling)
            if create_blender_object:
                try:
                    blender_object = self._create_blender_character(character_data)
                    character_data['blender_object'] = blender_object
                except Exception as e:
                    print(f"Warning: Blender object creation failed: {e}")
                    character_data['blender_object'] = None
            
            self.built_components = character_data
            return character_data
            
        except Exception as e:
            print(f"Critical error building character: {e}")
            return self._create_fallback_character(spec, center, str(e))
    
    def _get_default_joint_positions(self, center, proportions):
        """Get default joint positions when calculation fails"""
        head_size = proportions.get('head_size', 1.0)
        
        return {
            'head_center': (center[0], center[1], center[2] + head_size * 2),
            'torso_center': center,
            'left_shoulder': (center[0] - head_size * 0.7, center[1], center[2] + head_size * 0.5),
            'right_shoulder': (center[0] + head_size * 0.7, center[1], center[2] + head_size * 0.5),
            'left_hand': (center[0] - head_size * 1.5, center[1], center[2] - head_size * 0.5),
            'right_hand': (center[0] + head_size * 1.5, center[1], center[2] - head_size * 0.5),
            'left_hip': (center[0] - head_size * 0.3, center[1], center[2] - head_size * 1.0),
            'right_hip': (center[0] + head_size * 0.3, center[1], center[2] - head_size * 1.0),
            'left_foot': (center[0] - head_size * 0.3, center[1], center[2] - head_size * 3.0),
            'right_foot': (center[0] + head_size * 0.3, center[1], center[2] - head_size * 3.0)
        }
    
    def _create_fallback_character(self, spec, center, error_msg):
        """Create minimal character structure when main creation fails"""
        return {
            'metadata': {
                'spec': spec,
                'center': center,
                'error': error_msg,
                'fallback': True
            },
            'components': {
                'head': {'error': 'Failed to create'},
                'facial_features': {'error': 'Failed to create'},
                'torso': {'error': 'Failed to create'},
                'left_arm': {'error': 'Failed to create'},
                'right_arm': {'error': 'Failed to create'},
                'left_leg': {'error': 'Failed to create'},
                'right_leg': {'error': 'Failed to create'}
            }
        }
    
    # FIXED: Safe versions of all build methods
    def _build_head_safe(self, spec, head_center):
        """Build head with error handling"""
        try:
            return self._build_head(spec, head_center)
        except Exception as e:
            print(f"Head creation failed: {e}")
            return {'outline': [(head_center[0]-0.5, head_center[1], head_center[2]),
                               (head_center[0]+0.5, head_center[1], head_center[2]),
                               (head_center[0], head_center[1], head_center[2]+0.5),
                               (head_center[0]-0.5, head_center[1], head_center[2])]}
    
    def _build_facial_features_safe(self, spec, head_center):
        """Build facial features with error handling"""
        try:
            return self._build_facial_features(spec, head_center)
        except Exception as e:
            print(f"Facial features creation failed: {e}")
            return {
                'eyes': [[(head_center[0]-0.2, head_center[1], head_center[2]+0.1),
                         (head_center[0]-0.1, head_center[1], head_center[2]+0.1)]],
                'mouth': [[(head_center[0]-0.1, head_center[1], head_center[2]-0.1),
                          (head_center[0]+0.1, head_center[1], head_center[2]-0.1)]],
                'nose': [[(head_center[0], head_center[1], head_center[2])]]
            }
    
    def _build_torso_safe(self, spec, torso_center):
        """Build torso with error handling"""
        try:
            return self._build_torso(spec, torso_center)
        except Exception as e:
            print(f"Torso creation failed: {e}")
            return {'outline': [(torso_center[0]-0.5, torso_center[1], torso_center[2]+0.5),
                               (torso_center[0]+0.5, torso_center[1], torso_center[2]+0.5),
                               (torso_center[0]+0.5, torso_center[1], torso_center[2]-0.5),
                               (torso_center[0]-0.5, torso_center[1], torso_center[2]-0.5),
                               (torso_center[0]-0.5, torso_center[1], torso_center[2]+0.5)]}
    
    def _build_arm_safe(self, spec, shoulder_point, hand_point, side):
        """Build arm with error handling"""
        try:
            return self._build_arm(spec, shoulder_point, hand_point, side)
        except Exception as e:
            print(f"{side} arm creation failed: {e}")
            return {'outline': [shoulder_point, hand_point]}
    
    def _build_leg_safe(self, spec, hip_point, foot_point, side):
        """Build leg with error handling"""
        try:
            return self._build_leg(spec, hip_point, foot_point, side)
        except Exception as e:
            print(f"{side} leg creation failed: {e}")
            return {'outline': [hip_point, foot_point]}
    
    def _resolve_auto_specifications(self, spec: CharacterSpec) -> CharacterSpec:
        """
        Automatically determine unspecified character features based on
        personality, age, type, etc.
        """
        resolved_spec = CharacterSpec(
            name=spec.name,
            character_type=spec.character_type,
            age_group=spec.age_group,
            body_type=spec.body_type,
            gender=spec.gender,
            personality_traits=spec.personality_traits,
            style=spec.style,
            proportion_style=spec.proportion_style,
            height=spec.height,
            torso_type=spec.torso_type,
            expression=spec.expression,
            arm_type=spec.arm_type,
            leg_type=spec.leg_type,
            hand_type=spec.hand_type,
            foot_type=spec.foot_type,
            muscle_definition=spec.muscle_definition,
            line_style=spec.line_style,
            color_scheme=spec.color_scheme,
            special_features=spec.special_features
        )
        
        # Auto-determine head type
        if spec.head_type is None:
            try:
                resolved_spec.head_type = get_recommended_head_type(
                    spec.personality_traits, 'protagonist', spec.age_group
                )
            except Exception:
                resolved_spec.head_type = 'oval'  # Safe default
        else:
            resolved_spec.head_type = spec.head_type
        
        # Auto-determine facial features based on style and personality
        try:
            style_preset = get_style_preset(spec.style)
            expression_preset = get_expression_preset(spec.expression)
        except Exception:
            style_preset = {}
            expression_preset = {}
        
        if spec.eye_type is None:
            resolved_spec.eye_type = self._choose_feature_type('eye', spec, style_preset, expression_preset)
        else:
            resolved_spec.eye_type = spec.eye_type
        
        if spec.mouth_type is None:
            resolved_spec.mouth_type = self._choose_feature_type('mouth', spec, style_preset, expression_preset)
        else:
            resolved_spec.mouth_type = spec.mouth_type
        
        if spec.nose_type is None:
            resolved_spec.nose_type = self._choose_feature_type('nose', spec, style_preset, expression_preset)
        else:
            resolved_spec.nose_type = spec.nose_type
        
        return resolved_spec
    
    def _choose_feature_type(
        self, 
        feature_category: str, 
        spec: CharacterSpec, 
        style_preset: Dict[str, Any], 
        expression_preset: Dict[str, Any]
    ) -> str:
        """Choose appropriate feature type based on character attributes."""
        
        # Priority: expression -> style -> personality -> age -> default
        
        # Check expression preset first
        if feature_category + '_type' in expression_preset:
            return expression_preset[feature_category + '_type']
        
        # Check style preset
        default_key = f'default_{feature_category}_type'
        if default_key in style_preset:
            return style_preset[default_key]
        
        # Personality-based choices
        personality_mappings = {
            'eye': {
                'friendly': 'circle',
                'cute': 'circle', 
                'serious': 'almond',
                'mysterious': 'almond',
                'innocent': 'circle',
                'evil': 'almond'
            },
            'mouth': {
                'happy': 'smile',
                'friendly': 'smile',
                'sad': 'frown',
                'serious': 'line',
                'confused': 'wavy'
            },
            'nose': {
                'cute': 'dot',
                'serious': 'line',
                'strong': 'triangle',
                'innocent': 'dot'
            }
        }
        
        feature_map = personality_mappings.get(feature_category, {})
        for trait in spec.personality_traits:
            if trait in feature_map:
                return feature_map[trait]
        
        # Age-based defaults
        age_defaults = {
            'eye': {
                'baby': 'circle',
                'child': 'circle', 
                'teen': 'almond',
                'adult': 'oval',
                'elderly': 'oval'
            },
            'mouth': {
                'baby': 'line',
                'child': 'line',
                'teen': 'line', 
                'adult': 'line',
                'elderly': 'line'
            },
            'nose': {
                'baby': 'dot',
                'child': 'dot',
                'teen': 'dot',
                'adult': 'dot',
                'elderly': 'line'
            }
        }
        
        age_map = age_defaults.get(feature_category, {})
        if spec.age_group in age_map:
            return age_map[spec.age_group]
        
        # Final defaults
        final_defaults = {
            'eye': 'circle',
            'mouth': 'line', 
            'nose': 'dot'
        }
        
        return final_defaults.get(feature_category, 'circle')
    
    def _calculate_character_proportions(self, spec: CharacterSpec) -> Dict[str, float]:
        """Calculate all proportional measurements for the character."""
        
        try:
            # Get base body proportions
            body_props = get_body_proportions(spec.proportion_style, spec.age_group, spec.body_type)
        except Exception as e:
            print(f"Warning: Failed to get body proportions: {e}")
            body_props = {
                'total_height': 7.0,
                'shoulder_width': 1.5,
                'torso_height': 2.0,
                'limb_thickness_multiplier': 1.0
            }
        
        # Calculate head size from total height
        head_size = spec.height / body_props['total_height']
        
        try:
            # Calculate head proportions
            head_props = calculate_head_proportions(spec.head_type, spec.height, spec.proportion_style)
        except Exception as e:
            print(f"Warning: Failed to get head proportions: {e}")
            head_props = {}
        
        # Combine all proportions
        combined_props = {
            'head_size': head_size,
            'total_height': spec.height,
            **body_props,
            **head_props
        }
        
        return combined_props
    
    def _calculate_character_positions(self, center: Point, proportions: Dict[str, float]) -> Dict[str, Point]:
        """Calculate positions for all character joints and features."""
        
        head_size = proportions['head_size']
        
        try:
            # Use body_parts utility to calculate joint positions
            joint_positions = calculate_joint_positions(center, head_size, proportions)
        except Exception as e:
            print(f"Warning: Failed to calculate joint positions: {e}")
            joint_positions = self._get_default_joint_positions(center, proportions)
        
        return joint_positions
    
    def _build_head(self, spec: CharacterSpec, head_center: Point) -> Dict[str, PointList]:
        """Build the character's head shape."""
        
        # Use stored head_size
        head_size = self.built_components.get('head_size', 1.0)
        
        # Create head with style modifiers
        style_modifiers = {
            'line_style': spec.line_style,
            'corner_rounding': 0.1 if spec.style == 'cartoon' else 0.05
        }
        
        head_components = create_complete_head(
            center=head_center,
            head_type=spec.head_type,
            proportion_style=spec.proportion_style,
            age_group=spec.age_group,
            size_scale=head_size,
            style_modifiers=style_modifiers
        )
        
        return head_components
    
    def _build_facial_features(self, spec: CharacterSpec, head_center: Point) -> Dict[str, Any]:
        """Build all facial features positioned on the head."""
        
        # Use stored head_size
        head_size = self.built_components.get('head_size', 1.0)
        
        # Get feature positions for this head type
        feature_positions = get_head_feature_positions(
            spec.head_type, head_size, spec.age_group
        )
        
        # Translate positions to head center
        positioned_features = {}
        for feature_name, relative_pos in feature_positions.items():
            absolute_pos = (
                head_center[0] + relative_pos[0],
                head_center[1] + relative_pos[1],
                head_center[2] + relative_pos[2]
            )
            positioned_features[feature_name] = absolute_pos
        
        # Create facial features
        facial_components = create_complete_face_features(
            center=head_center,
            eye_type=spec.eye_type,
            mouth_type=spec.mouth_type,
            nose_type=spec.nose_type,
            brow_type='line',  # Default for now
            expression=spec.expression,
            style=spec.style,
            feature_scale=head_size
        )
        
        return facial_components
    
    def _build_torso(self, spec: CharacterSpec, torso_center: Point) -> Dict[str, PointList]:
        """Build the character's torso."""
        
        # Use stored proportions
        proportions = self.built_components.get('proportions', {})
        torso_width = proportions.get('shoulder_width', 1.5)
        torso_height = proportions.get('torso_height', 2.0)
        
        # Choose torso creation function
        if spec.torso_type == 'cylinder':
            torso_components = create_torso_cylinder(
                center=torso_center,
                width=torso_width,
                height=torso_height,
                body_type=spec.body_type,
                age_group=spec.age_group,
                gender=spec.gender
            )
        elif spec.torso_type == 'oval':
            torso_components = create_torso_oval(
                center=torso_center,
                width=torso_width,
                height=torso_height,
                body_type=spec.body_type,
                age_group=spec.age_group,
                gender=spec.gender
            )
        else:
            # Default to cylinder
            torso_components = create_torso_cylinder(
                center=torso_center,
                width=torso_width,
                height=torso_height,
                body_type=spec.body_type,
                age_group=spec.age_group,
                gender=spec.gender
            )
        
        return torso_components
    
    def _build_arm(self, spec: CharacterSpec, shoulder_point: Point, hand_point: Point, side: str) -> Dict[str, PointList]:
        """Build a complete arm."""
        
        # Use stored proportions
        proportions = self.built_components.get('proportions', {})
        limb_thickness_mult = proportions.get('limb_thickness_multiplier', 1.0)
        
        # Calculate thickness based on body type and age
        base_thickness = 0.3 * limb_thickness_mult
        
        if spec.age_group == 'baby':
            base_thickness *= 1.2
        elif spec.age_group == 'child':
            base_thickness *= 1.1
        elif spec.age_group == 'elderly':
            base_thickness *= 0.9
        
        arm_components = create_complete_arm(
            shoulder_point=shoulder_point,
            hand_point=hand_point,
            elbow_bend=0.3,
            upper_arm_thickness=base_thickness,
            forearm_thickness=base_thickness * 0.8,
            hand_type=spec.hand_type,
            hand_size=base_thickness * 0.8,
            style=spec.style,
            age_group=spec.age_group,
            muscle_definition=spec.muscle_definition
        )
        
        return arm_components
    
    def _build_leg(self, spec: CharacterSpec, hip_point: Point, foot_point: Point, side: str) -> Dict[str, PointList]:
        """Build a complete leg."""
        
        # Use stored proportions
        proportions = self.built_components.get('proportions', {})
        limb_thickness_mult = proportions.get('limb_thickness_multiplier', 1.0)
        
        # Calculate thickness based on body type and age
        base_thickness = 0.35 * limb_thickness_mult
        
        if spec.age_group == 'baby':
            base_thickness *= 1.2
        elif spec.age_group == 'child':
            base_thickness *= 1.1
        elif spec.age_group == 'elderly':
            base_thickness *= 0.9
        
        leg_components = create_complete_leg(
            hip_point=hip_point,
            foot_point=foot_point,
            knee_bend=0.2,
            thigh_thickness=base_thickness,
            shin_thickness=base_thickness * 0.8,
            foot_type=spec.foot_type,
            foot_size=base_thickness * 1.8,
            style=spec.style,
            age_group=spec.age_group,
            muscle_definition=spec.muscle_definition
        )
        
        return leg_components
    
    def _apply_global_style_modifiers(self, character_data: Dict[str, Any], spec: CharacterSpec) -> Dict[str, Any]:
        """Apply style-wide modifiers to all character components."""
        
        # Apply line style modifications
        if spec.line_style == 'sketchy':
            character_data = self._apply_sketchy_style(character_data)
        elif spec.line_style == 'clean':
            character_data = self._apply_clean_style(character_data)
        elif spec.line_style == 'wobbly':
            character_data = self._apply_wobbly_style(character_data)
        
        return character_data
    
    def _apply_sketchy_style(self, character_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply sketchy line style to all components."""
        try:
            from shape_modifiers import apply_sketchy_style
        except ImportError:
            print("Warning: shape_modifiers not available for sketchy style")
            return character_data
        
        def apply_to_component(component_dict):
            if isinstance(component_dict, dict):
                modified = {}
                for key, value in component_dict.items():
                    if isinstance(value, list) and value and isinstance(value[0], tuple):
                        # This is a point list
                        try:
                            modified[key] = apply_sketchy_style(value, roughness=0.02)
                        except Exception:
                            modified[key] = value  # Keep original if modification fails
                    elif isinstance(value, dict):
                        modified[key] = apply_to_component(value)
                    else:
                        modified[key] = value
                return modified
            return component_dict
        
        # Apply to all components
        for component_name, component_data in character_data['components'].items():
            character_data['components'][component_name] = apply_to_component(component_data)
        
        return character_data
    
    def _apply_clean_style(self, character_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply clean vector style to all components."""
        try:
            from shape_modifiers import apply_clean_vector_style
        except ImportError:
            print("Warning: shape_modifiers not available for clean style")
            return character_data
        
        def apply_to_component(component_dict):
            if isinstance(component_dict, dict):
                modified = {}
                for key, value in component_dict.items():
                    if isinstance(value, list) and value and isinstance(value[0], tuple):
                        # This is a point list
                        try:
                            modified[key] = apply_clean_vector_style(value)
                        except Exception:
                            modified[key] = value  # Keep original if modification fails
                    elif isinstance(value, dict):
                        modified[key] = apply_to_component(value)
                    else:
                        modified[key] = value
                return modified
            return component_dict
        
        # Apply to all components
        for component_name, component_data in character_data['components'].items():
            character_data['components'][component_name] = apply_to_component(component_data)
        
        return character_data
    
    def _apply_wobbly_style(self, character_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply rubber hose wobbly style to all components."""
        try:
            from shape_modifiers import apply_wobbly_style
        except ImportError:
            print("Warning: shape_modifiers not available for wobbly style")
            return character_data
        
        def apply_to_component(component_dict):
            if isinstance(component_dict, dict):
                modified = {}
                for key, value in component_dict.items():
                    if isinstance(value, list) and value and isinstance(value[0], tuple):
                        # This is a point list
                        try:
                            modified[key] = apply_wobbly_style(value, wobble_frequency=2.0, wobble_amplitude=0.03)
                        except Exception:
                            modified[key] = value  # Keep original if modification fails
                    elif isinstance(value, dict):
                        modified[key] = apply_to_component(value)
                    else:
                        modified[key] = value
                return modified
            return component_dict
        
        # Apply to all components
        for component_name, component_data in character_data['components'].items():
            character_data['components'][component_name] = apply_to_component(component_data)
        
        return character_data
    
    def _create_blender_character(self, character_data: Dict[str, Any]) -> Any:
        """Create Blender Grease Pencil object from character data."""
        
        if not GREASE_PENCIL_AVAILABLE:
            print("Warning: Grease Pencil functionality not available - skipping Blender object creation")
            return None
        
        spec = character_data['metadata']['spec']
        
        # Create main GP object
        gp_obj, gp_data = create_grease_pencil_object(f"Character_{spec.name}")
        
        if not gp_obj or not gp_data:
            print("Warning: Failed to create Grease Pencil object")
            return None
        
        # Create materials based on color scheme
        materials = create_standard_materials(gp_data)
        
        # Add custom materials from color scheme
        for color_name, color_value in spec.color_scheme.items():
            mat, mat_index = get_or_create_material(
                gp_data,
                f"{spec.name}_{color_name}",
                stroke_color=color_value,
                fill_color=color_value
            )
            materials[color_name] = mat_index
        
        # Create layers for different component types
        try:
            from grease_pencil_utils import get_or_create_layer
            
            head_layer = get_or_create_layer(gp_data, "Head")
            facial_layer = get_or_create_layer(gp_data, "Facial_Features")
            torso_layer = get_or_create_layer(gp_data, "Torso")
            arms_layer = get_or_create_layer(gp_data, "Arms")
            legs_layer = get_or_create_layer(gp_data, "Legs")
            
            # Create frame at frame 1
            from grease_pencil_utils import get_or_create_frame
            
            head_frame = get_or_create_frame(head_layer, 1)
            facial_frame = get_or_create_frame(facial_layer, 1)
            torso_frame = get_or_create_frame(torso_layer, 1)
            arms_frame = get_or_create_frame(arms_layer, 1)
            legs_frame = get_or_create_frame(legs_layer, 1)
            
            # Convert character components to strokes
            self._add_component_strokes(character_data['components']['head'], head_frame, materials, 'outline')
            self._add_component_strokes(character_data['components']['facial_features'], facial_frame, materials, 'outline')
            self._add_component_strokes(character_data['components']['torso'], torso_frame, materials, 'outline')
            
            # Arms
            self._add_component_strokes(character_data['components']['left_arm'], arms_frame, materials, 'outline')
            self._add_component_strokes(character_data['components']['right_arm'], arms_frame, materials, 'outline')
            
            # Legs
            self._add_component_strokes(character_data['components']['left_leg'], legs_frame, materials, 'outline')
            self._add_component_strokes(character_data['components']['right_leg'], legs_frame, materials, 'outline')
            
        except Exception as e:
            print(f"Warning: Failed to create GP layers/frames: {e}")
        
        return gp_obj
    
    def _add_component_strokes(
        self, 
        component_dict: Dict[str, Any], 
        frame: Any, 
        materials: Dict[str, int], 
        default_material: str
    ) -> None:
        """Recursively add all point lists in a component as strokes."""
        
        stroke_data = []
        
        def collect_strokes(data, material_key=default_material):
            if isinstance(data, dict):
                for key, value in data.items():
                    if isinstance(value, list) and value and len(value) > 0 and isinstance(value[0], (tuple, list)):
                        # This is a point list - add as stroke
                        stroke_data.append({
                            'points': value,
                            'material_index': materials.get(material_key, 0),
                            'line_width': 3
                        })
                    elif isinstance(value, dict):
                        # Recursively process nested dictionaries
                        collect_strokes(value, material_key)
            elif isinstance(data, list) and data and len(data) > 0 and isinstance(data[0], (tuple, list)):
                # Direct point list
                stroke_data.append({
                    'points': data,
                    'material_index': materials.get(material_key, 0),
                    'line_width': 3
                })
        
        # Collect all strokes from the component
        collect_strokes(component_dict)
        
        # Add strokes to the frame
        if stroke_data:
            try:
                create_multiple_strokes(frame.drawing, stroke_data)
            except Exception as e:
                print(f"Warning: Failed to create strokes: {e}")


# ============================================================================
# FIXED CONVENIENCE FUNCTIONS
# ============================================================================

def create_character_safe(spec_dict, center=(0, 0, 0)):
    """
    Safely create a character from a specification dictionary.
    
    FIXED: Now properly handles any input type and validates parameters.
    """
    try:
        # Create spec with proper validation
        if isinstance(spec_dict, dict):
            spec = CharacterSpec(**spec_dict)
        elif hasattr(spec_dict, '__dict__'):
            # If it's already a CharacterSpec-like object
            spec = spec_dict
        else:
            # Fallback to minimal spec
            spec = CharacterSpec(name=str(spec_dict))
        
        # Create character
        builder = CharacterBuilder()
        return builder.build_character(spec, center)
        
    except Exception as e:
        print(f"Error creating character: {e}")
        # Return a minimal character structure
        return {
            'metadata': {
                'spec': CharacterSpec(),
                'error': str(e)
            },
            'components': {},
            'creation_failed': True
        }

def create_character(
    name: str = "Character",
    character_type: CharacterType = 'human',
    personality_traits: PersonalityType = None,
    age_group: AgeGroup = 'adult',
    style: StyleType = 'cartoon',
    height: float = 5.0,
    center: Point = (0, 0, 0),
    **kwargs
) -> Dict[str, Any]:
    """
    Convenience function to quickly create a character with common parameters.
    
    FIXED: Now uses the safe creation method.
    
    Args:
        name: Character name
        character_type: Type of character ('human', 'animal', etc.)
        personality_traits: List of personality traits
        age_group: Age category
        style: Art style
        height: Total character height
        center: Center position
        **kwargs: Additional CharacterSpec parameters
    
    Returns:
        Complete character data dictionary
    """
    spec_dict = {
        'name': name,
        'character_type': character_type,
        'personality_traits': personality_traits or [],
        'age_group': age_group,
        'style': style,
        'height': height,
        **kwargs
    }
    
    return create_character_safe(spec_dict, center)


def create_character_from_description(
    description: str,
    name: str = "Character",
    center: Point = (0, 0, 0)
) -> Dict[str, Any]:
    """
    Create a character from a text description by parsing common descriptors.
    
    FIXED: Now uses the safe creation method.
    
    Args:
        description: Text description (e.g., "friendly cartoon child with big eyes")
        name: Character name
        center: Center position
    
    Returns:
        Complete character data dictionary
    """
    description_lower = description.lower()
    
    # Parse character type
    character_type = 'human'
    if any(word in description_lower for word in ['animal', 'cat', 'dog', 'bear', 'fox']):
        character_type = 'animal'
    elif any(word in description_lower for word in ['robot', 'android', 'mechanical']):
        character_type = 'robot'
    elif any(word in description_lower for word in ['monster', 'creature', 'beast']):
        character_type = 'monster'
    elif any(word in description_lower for word in ['elf', 'fairy', 'wizard', 'magic']):
        character_type = 'fantasy'
    
    # Parse age group
    age_group = 'adult'
    if any(word in description_lower for word in ['baby', 'infant', 'toddler']):
        age_group = 'baby'
    elif any(word in description_lower for word in ['child', 'kid', 'young']):
        age_group = 'child'
    elif any(word in description_lower for word in ['teen', 'teenager', 'adolescent']):
        age_group = 'teen'
    elif any(word in description_lower for word in ['elderly', 'old', 'senior']):
        age_group = 'elderly'
    
    # Parse style
    style = 'cartoon'
    if any(word in description_lower for word in ['anime', 'manga']):
        style = 'anime'
    elif any(word in description_lower for word in ['chibi', 'cute', 'kawaii']):
        style = 'chibi'
    elif any(word in description_lower for word in ['realistic', 'detailed']):
        style = 'realistic'
    elif any(word in description_lower for word in ['rubber hose', 'vintage', 'classic']):
        style = 'rubber_hose'
    
    # Parse personality traits
    personality_traits = []
    trait_words = {
        'friendly': ['friendly', 'nice', 'kind'],
        'happy': ['happy', 'cheerful', 'joyful'],
        'sad': ['sad', 'depressed', 'melancholy'],
        'angry': ['angry', 'mad', 'furious'],
        'cute': ['cute', 'adorable', 'sweet'],
        'serious': ['serious', 'stern', 'stoic'],
        'mysterious': ['mysterious', 'enigmatic', 'secretive'],
        'brave': ['brave', 'courageous', 'heroic'],
        'silly': ['silly', 'goofy', 'funny'],
        'evil': ['evil', 'villainous', 'wicked'],
        'innocent': ['innocent', 'pure', 'naive']
    }
    
    for trait, words in trait_words.items():
        if any(word in description_lower for word in words):
            personality_traits.append(trait)
    
    # Parse physical features
    expression = 'neutral'
    if any(word in description_lower for word in ['smiling', 'smile', 'grinning']):
        expression = 'happy'
    elif any(word in description_lower for word in ['frowning', 'frown', 'sad']):
        expression = 'sad'
    elif any(word in description_lower for word in ['angry', 'mad', 'scowling']):
        expression = 'angry'
    elif any(word in description_lower for word in ['surprised', 'shocked', 'amazed']):
        expression = 'surprised'
    
    # Determine eye type from description
    eye_type = None
    if any(word in description_lower for word in ['big eyes', 'large eyes', 'huge eyes']):
        eye_type = 'circle'
    elif any(word in description_lower for word in ['narrow eyes', 'thin eyes']):
        eye_type = 'almond'
    
    spec_dict = {
        'name': name,
        'character_type': character_type,
        'age_group': age_group,
        'personality_traits': personality_traits,
        'style': style,
        'expression': expression,
        'eye_type': eye_type
    }
    
    return create_character_safe(spec_dict, center)


def get_character_variants(
    base_spec: CharacterSpec,
    variant_count: int = 3,
    center: Point = (0, 0, 0)
) -> List[Dict[str, Any]]:
    """
    Generate multiple character variants from a base specification.
    
    FIXED: Now uses safe creation methods.
    
    Args:
        base_spec: Base character specification
        variant_count: Number of variants to generate
        center: Base center position
    
    Returns:
        List of character data dictionaries
    """
    variants = []
    
    # Different expression variants
    expressions = ['neutral', 'happy', 'sad', 'surprised', 'angry']
    
    # Different style variants
    styles = ['cartoon', 'anime', 'chibi'] if base_spec.style == 'cartoon' else [base_spec.style]
    
    # Different body type variants
    body_types = ['slim', 'average', 'stocky']
    
    for i in range(variant_count):
        try:
            variant_dict = {
                'name': f"{base_spec.name}_Variant_{i+1}",
                'character_type': base_spec.character_type,
                'age_group': base_spec.age_group,
                'body_type': body_types[i % len(body_types)],
                'gender': base_spec.gender,
                'personality_traits': base_spec.personality_traits,
                'style': styles[i % len(styles)],
                'proportion_style': base_spec.proportion_style,
                'height': base_spec.height,
                'head_type': base_spec.head_type,
                'torso_type': base_spec.torso_type,
                'expression': expressions[i % len(expressions)],
                'eye_type': base_spec.eye_type,
                'mouth_type': base_spec.mouth_type,
                'nose_type': base_spec.nose_type,
                'arm_type': base_spec.arm_type,
                'leg_type': base_spec.leg_type,
                'hand_type': base_spec.hand_type,
                'foot_type': base_spec.foot_type,
                'muscle_definition': base_spec.muscle_definition,
                'line_style': base_spec.line_style,
                'color_scheme': base_spec.color_scheme,
                'special_features': base_spec.special_features
            }
            
            # Offset position for each variant
            variant_center = (
                center[0] + (i * 6),  # Space variants 6 units apart
                center[1],
                center[2]
            )
            
            variant_character = create_character_safe(variant_dict, variant_center)
            variants.append(variant_character)
            
        except Exception as e:
            print(f"Warning: Failed to create variant {i+1}: {e}")
    
    return variants


# ============================================================================
# ANIMATION HELPERS - FIXED
# ============================================================================

def animate_character_expression(
    character_data: Dict[str, Any],
    from_expression: str,
    to_expression: str,
    frame_start: int = 1,
    frame_end: int = 30
) -> Dict[str, Any]:
    """
    Create expression animation for a character between two expressions.
    
    FIXED: Added error handling for animation creation.
    
    Args:
        character_data: Existing character data
        from_expression: Starting expression
        to_expression: Target expression
        frame_start: Animation start frame
        frame_end: Animation end frame
    
    Returns:
        Updated character data with animation keyframes
    """
    # This would integrate with the facial_features animation system
    try:
        spec = character_data['metadata']['spec']
        
        if 'blender_object' in character_data and character_data['blender_object']:
            try:
                # Use the facial features animation system
                animate_facial_expression_transition(
                    character_data['blender_object'],
                    from_expression,
                    to_expression,
                    frame_start,
                    frame_end
                )
                
                # Update metadata
                character_data['metadata']['animation'] = {
                    'type': 'expression_transition',
                    'from_expression': from_expression,
                    'to_expression': to_expression,
                    'frame_start': frame_start,
                    'frame_end': frame_end
                }
                
            except Exception as e:
                print(f"Warning: Failed to create expression animation: {e}")
        
    except Exception as e:
        print(f"Warning: Animation setup failed: {e}")
    
    return character_data


def create_character_lineup(
    character_specs: List[CharacterSpec],
    spacing: float = 6.0,
    center: Point = (0, 0, 0)
) -> List[Dict[str, Any]]:
    """
    Create a lineup of multiple characters positioned side by side.
    
    FIXED: Now uses safe character creation.
    
    Args:
        character_specs: List of character specifications
        spacing: Distance between characters
        center: Center position for the lineup
    
    Returns:
        List of character data dictionaries
    """
    characters = []
    
    # Calculate starting position to center the lineup
    total_width = (len(character_specs) - 1) * spacing
    start_x = center[0] - total_width / 2
    
    for i, spec in enumerate(character_specs):
        try:
            character_center = (
                start_x + i * spacing,
                center[1],
                center[2]
            )
            
            # Convert spec to dict if needed for safe creation
            if isinstance(spec, CharacterSpec):
                spec_dict = spec.__dict__.copy()
            else:
                spec_dict = spec
            
            character_data = create_character_safe(spec_dict, character_center)
            characters.append(character_data)
            
        except Exception as e:
            print(f"Warning: Failed to create character {i+1} in lineup: {e}")
    
    return characters