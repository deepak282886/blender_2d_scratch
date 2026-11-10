"""
component_assembler.py - Component Assembly Engine

Takes positioned components from instruction_executor and assembles them into complete assets.
Handles spatial relationships, connections, constraints, and hierarchical assembly.

Input: List of ComponentResult objects with geometry and positioning
Output: Complete assembled assets ready for scene generation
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
from typing import List, Dict, Any, Tuple, Optional, Union
from dataclasses import dataclass, field
from copy import deepcopy

# Import base utilities for spatial operations
from point_utils import (
    Point, PointList, translate_points, scale_points, rotate_points_2d,
    calculate_bounding_box, distance_between_points, interpolate_points
)

# Import ComponentResult from instruction_executor
# (This would normally be imported, but defining locally for completeness)
@dataclass
class ComponentResult:
    """Result from instruction execution."""
    name: str
    geometry: Union[PointList, List[PointList]]
    material: str
    position: List[float]
    dimensions: Dict[str, Any]
    instances: int
    metadata: Dict[str, Any]

@dataclass
class SpatialRelationship:
    """Defines how components relate spatially."""
    type: str  # 'attach_to', 'position_relative', 'align_with', 'distribute_along'
    source_component: str
    target_component: str
    parameters: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AssemblyConstraint:
    """Defines constraints for component assembly."""
    type: str  # 'no_overlap', 'maintain_distance', 'keep_parallel', 'stay_within_bounds'
    components: List[str]
    parameters: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AssembledAsset:
    """Complete assembled asset with all components."""
    name: str
    components: Dict[str, ComponentResult]
    relationships: List[SpatialRelationship]
    constraints: List[AssemblyConstraint]
    assembly_hierarchy: Dict[str, List[str]]  # parent -> [children]
    global_bounds: Tuple[Point, Point]
    metadata: Dict[str, Any]

class ComponentAssembler:
    """
    Assembles individual components into complete assets.
    Handles spatial relationships, constraints, and hierarchical assembly.
    """
    
    def __init__(self):
        self.tolerance = 0.001  # Spatial tolerance for assembly operations
        self.assembly_log = []
        
    def assemble_asset(
        self,
        components: List[ComponentResult],
        relationships: List[SpatialRelationship],
        constraints: Optional[List[AssemblyConstraint]] = None,
        asset_name: str = "assembled_asset"
    ) -> AssembledAsset:
        """
        Assemble components into a complete asset.
        
        Args:
            components: List of component results from instruction executor
            relationships: Spatial relationships between components
            constraints: Optional assembly constraints
            asset_name: Name for the assembled asset
            
        Returns:
            Complete assembled asset
        """
        if constraints is None:
            constraints = []
            
        self.assembly_log = []
        
        try:
            # Step 1: Validate inputs
            self._validate_assembly_inputs(components, relationships, constraints)
            
            # Step 2: Build component lookup
            component_dict = {comp.name: comp for comp in components}
            
            # Step 3: Build assembly hierarchy
            hierarchy = self._build_assembly_hierarchy(components, relationships)
            
            # Step 4: Apply spatial relationships
            positioned_components = self._apply_spatial_relationships(
                component_dict, relationships, hierarchy
            )
            
            # Step 5: Validate and resolve constraints
            final_components = self._resolve_assembly_constraints(
                positioned_components, constraints
            )
            
            # Step 6: Calculate global bounds
            global_bounds = self._calculate_global_bounds(final_components)
            
            # Step 7: Create assembled asset
            assembled_asset = AssembledAsset(
                name=asset_name,
                components=final_components,
                relationships=relationships,
                constraints=constraints,
                assembly_hierarchy=hierarchy,
                global_bounds=global_bounds,
                metadata={
                    'component_count': len(final_components),
                    'assembly_log': self.assembly_log.copy(),
                    'successful_relationships': len([r for r in relationships if self._relationship_applied_successfully(r)]),
                    'constraint_violations': self._check_constraint_violations(final_components, constraints)
                }
            )
            
            return assembled_asset
            
        except Exception as e:
            # Create fallback asset with components in original positions
            self.assembly_log.append(f"Assembly failed: {str(e)}")
            return self._create_fallback_asset(components, asset_name, str(e))
    
    def _validate_assembly_inputs(
        self,
        components: List[ComponentResult],
        relationships: List[SpatialRelationship],
        constraints: List[AssemblyConstraint]
    ):
        """Validate assembly inputs for correctness."""
        
        if not components:
            raise ValueError("No components provided for assembly")
        
        component_names = {comp.name for comp in components}
        
        # Validate relationship references
        for rel in relationships:
            if rel.source_component not in component_names:
                raise ValueError(f"Relationship references unknown source component: {rel.source_component}")
            if rel.target_component not in component_names:
                raise ValueError(f"Relationship references unknown target component: {rel.target_component}")
        
        # Validate constraint references
        for constraint in constraints:
            for comp_name in constraint.components:
                if comp_name not in component_names:
                    raise ValueError(f"Constraint references unknown component: {comp_name}")
    
    def _build_assembly_hierarchy(
        self,
        components: List[ComponentResult],
        relationships: List[SpatialRelationship]
    ) -> Dict[str, List[str]]:
        """Build hierarchy of parent-child relationships."""
        
        hierarchy = {}
        all_children = set()
        
        # Initialize hierarchy with all components as potential parents
        for comp in components:
            hierarchy[comp.name] = []
        
        # Build parent-child relationships from spatial relationships
        for rel in relationships:
            if rel.type in ['attach_to', 'position_relative']:
                # Source attaches to target, making target the parent
                parent = rel.target_component
                child = rel.source_component
                
                if child not in hierarchy[parent]:
                    hierarchy[parent].append(child)
                all_children.add(child)
        
        # Remove children from top-level parents (they're not root components)
        for child in all_children:
            if child in hierarchy and child in all_children:
                # Keep the entry but mark it as non-root
                pass
        
        self.assembly_log.append(f"Built hierarchy with {len(hierarchy)} parent nodes")
        return hierarchy
    
    def _apply_spatial_relationships(
        self,
        components: Dict[str, ComponentResult],
        relationships: List[SpatialRelationship],
        hierarchy: Dict[str, List[str]]
    ) -> Dict[str, ComponentResult]:
        """Apply spatial relationships to position components correctly."""
        
        positioned_components = deepcopy(components)
        relationship_order = self._determine_relationship_order(relationships, hierarchy)
        
        for rel in relationship_order:
            try:
                if rel.type == 'attach_to':
                    self._apply_attach_to_relationship(positioned_components, rel)
                elif rel.type == 'position_relative':
                    self._apply_position_relative_relationship(positioned_components, rel)
                elif rel.type == 'align_with':
                    self._apply_align_with_relationship(positioned_components, rel)
                elif rel.type == 'distribute_along':
                    self._apply_distribute_along_relationship(positioned_components, rel)
                else:
                    self.assembly_log.append(f"Unknown relationship type: {rel.type}")
                    
            except Exception as e:
                self.assembly_log.append(f"Failed to apply relationship {rel.type}: {str(e)}")
        
        return positioned_components
    
    def _determine_relationship_order(
        self,
        relationships: List[SpatialRelationship],
        hierarchy: Dict[str, List[str]]
    ) -> List[SpatialRelationship]:
        """Determine the order to apply relationships based on dependencies."""
        
        # Simple approach: apply parent attachments before child attachments
        ordered_relationships = []
        applied_components = set()
        
        # First pass: root component relationships
        for rel in relationships:
            if rel.target_component not in [r.source_component for r in relationships]:
                # This target isn't a source for anything else, so it's likely a root
                ordered_relationships.append(rel)
                applied_components.add(rel.source_component)
        
        # Subsequent passes: components that depend on already-positioned components
        remaining_relationships = [rel for rel in relationships if rel not in ordered_relationships]
        max_iterations = len(relationships)
        iterations = 0
        
        while remaining_relationships and iterations < max_iterations:
            progress_made = False
            
            for rel in remaining_relationships[:]:  # Copy list to modify during iteration
                if rel.target_component in applied_components or iterations == 0:
                    ordered_relationships.append(rel)
                    remaining_relationships.remove(rel)
                    applied_components.add(rel.source_component)
                    progress_made = True
            
            if not progress_made:
                # Add remaining relationships in original order to prevent infinite loop
                ordered_relationships.extend(remaining_relationships)
                break
                
            iterations += 1
        
        self.assembly_log.append(f"Ordered {len(ordered_relationships)} relationships for application")
        return ordered_relationships
    
    def _apply_attach_to_relationship(
        self,
        components: Dict[str, ComponentResult],
        relationship: SpatialRelationship
    ):
        """Apply 'attach_to' relationship - connects one component to another."""
        
        source_comp = components[relationship.source_component]
        target_comp = components[relationship.target_component]
        
        # Get attachment parameters
        params = relationship.parameters
        attachment_point = params.get('attachment_point', 'center')  # 'center', 'edge', 'corner'
        offset = params.get('offset', [0, 0, 0])
        side = params.get('side', 'top')  # 'top', 'bottom', 'left', 'right', 'front', 'back'
        
        # Calculate target attachment position
        target_bounds = self._get_component_bounds(target_comp)
        attachment_position = self._calculate_attachment_position(
            target_bounds, attachment_point, side
        )
        
        # Apply offset
        final_position = [
            attachment_position[0] + offset[0],
            attachment_position[1] + offset[1],
            attachment_position[2] + offset[2]
        ]
        
        # Update source component position
        source_comp.position = final_position
        source_comp.geometry = self._reposition_geometry(source_comp.geometry, final_position)
        
        self.assembly_log.append(
            f"Attached {relationship.source_component} to {relationship.target_component} at {side}"
        )
    
    def _apply_position_relative_relationship(
        self,
        components: Dict[str, ComponentResult],
        relationship: SpatialRelationship
    ):
        """Apply 'position_relative' relationship - positions relative to another component."""
        
        source_comp = components[relationship.source_component]
        target_comp = components[relationship.target_component]
        
        params = relationship.parameters
        relative_position = params.get('relative_position', [1, 0, 0])  # Relative offset
        maintain_orientation = params.get('maintain_orientation', True)
        
        # Calculate new position
        target_pos = target_comp.position
        new_position = [
            target_pos[0] + relative_position[0],
            target_pos[1] + relative_position[1],
            target_pos[2] + relative_position[2]
        ]
        
        # Update source component
        source_comp.position = new_position
        source_comp.geometry = self._reposition_geometry(source_comp.geometry, new_position)
        
        self.assembly_log.append(
            f"Positioned {relationship.source_component} relative to {relationship.target_component}"
        )
    
    def _apply_align_with_relationship(
        self,
        components: Dict[str, ComponentResult],
        relationship: SpatialRelationship
    ):
        """Apply 'align_with' relationship - aligns components along specified axes."""
        
        source_comp = components[relationship.source_component]
        target_comp = components[relationship.target_component]
        
        params = relationship.parameters
        align_axes = params.get('axes', ['x'])  # List of axes to align: 'x', 'y', 'z'
        alignment_type = params.get('type', 'center')  # 'center', 'min', 'max'
        
        target_bounds = self._get_component_bounds(target_comp)
        source_bounds = self._get_component_bounds(source_comp)
        
        new_position = source_comp.position.copy()
        
        for axis in align_axes:
            axis_index = {'x': 0, 'y': 1, 'z': 2}[axis]
            
            if alignment_type == 'center':
                target_center = (target_bounds[0][axis_index] + target_bounds[1][axis_index]) / 2
                source_center = (source_bounds[0][axis_index] + source_bounds[1][axis_index]) / 2
                offset = target_center - source_center
            elif alignment_type == 'min':
                offset = target_bounds[0][axis_index] - source_bounds[0][axis_index]
            else:  # max
                offset = target_bounds[1][axis_index] - source_bounds[1][axis_index]
            
            new_position[axis_index] += offset
        
        # Update source component
        source_comp.position = new_position
        source_comp.geometry = self._reposition_geometry(source_comp.geometry, new_position)
        
        self.assembly_log.append(
            f"Aligned {relationship.source_component} with {relationship.target_component} on {align_axes}"
        )
    
    def _apply_distribute_along_relationship(
        self,
        components: Dict[str, ComponentResult],
        relationship: SpatialRelationship
    ):
        """Apply 'distribute_along' relationship - distributes components along a path or edge."""
        
        # This is more complex and would handle distributing multiple instances
        # For now, implement a simplified version
        
        source_comp = components[relationship.source_component]
        target_comp = components[relationship.target_component]
        
        params = relationship.parameters
        distribution_type = params.get('type', 'linear')  # 'linear', 'circular', 'edge'
        count = params.get('count', source_comp.instances)
        spacing = params.get('spacing', 1.0)
        
        if distribution_type == 'linear':
            # Distribute along a line
            target_bounds = self._get_component_bounds(target_comp)
            start_pos = target_bounds[0]
            end_pos = target_bounds[1]
            
            # Create distributed positions
            distributed_geometry = []
            for i in range(count):
                t = i / (count - 1) if count > 1 else 0
                position = [
                    start_pos[0] + (end_pos[0] - start_pos[0]) * t,
                    start_pos[1] + (end_pos[1] - start_pos[1]) * t,
                    start_pos[2] + (end_pos[2] - start_pos[2]) * t
                ]
                
                positioned_geom = self._reposition_geometry(source_comp.geometry, position)
                if isinstance(source_comp.geometry, list) and len(source_comp.geometry) > 0:
                    if isinstance(source_comp.geometry[0], tuple):
                        # Single geometry
                        distributed_geometry.extend(positioned_geom)
                    else:
                        # Multiple geometries
                        distributed_geometry.append(positioned_geom)
                else:
                    distributed_geometry.append(positioned_geom)
            
            source_comp.geometry = distributed_geometry
            
        self.assembly_log.append(
            f"Distributed {count} instances of {relationship.source_component} along {relationship.target_component}"
        )
    
    def _resolve_assembly_constraints(
        self,
        components: Dict[str, ComponentResult],
        constraints: List[AssemblyConstraint]
    ) -> Dict[str, ComponentResult]:
        """Resolve assembly constraints by adjusting component positions."""
        
        constrained_components = deepcopy(components)
        
        for constraint in constraints:
            try:
                if constraint.type == 'no_overlap':
                    self._resolve_no_overlap_constraint(constrained_components, constraint)
                elif constraint.type == 'maintain_distance':
                    self._resolve_maintain_distance_constraint(constrained_components, constraint)
                elif constraint.type == 'keep_parallel':
                    self._resolve_keep_parallel_constraint(constrained_components, constraint)
                elif constraint.type == 'stay_within_bounds':
                    self._resolve_stay_within_bounds_constraint(constrained_components, constraint)
                else:
                    self.assembly_log.append(f"Unknown constraint type: {constraint.type}")
                    
            except Exception as e:
                self.assembly_log.append(f"Failed to resolve constraint {constraint.type}: {str(e)}")
        
        return constrained_components
    
    def _resolve_no_overlap_constraint(
        self,
        components: Dict[str, ComponentResult],
        constraint: AssemblyConstraint
    ):
        """Resolve overlapping components by moving them apart."""
        
        component_names = constraint.components
        min_separation = constraint.parameters.get('min_separation', 0.1)
        
        for i, comp1_name in enumerate(component_names):
            for comp2_name in component_names[i+1:]:
                comp1 = components[comp1_name]
                comp2 = components[comp2_name]
                
                bounds1 = self._get_component_bounds(comp1)
                bounds2 = self._get_component_bounds(comp2)
                
                if self._bounds_overlap(bounds1, bounds2):
                    # Move comp2 away from comp1
                    separation_vector = self._calculate_separation_vector(bounds1, bounds2, min_separation)
                    new_position = [
                        comp2.position[0] + separation_vector[0],
                        comp2.position[1] + separation_vector[1],
                        comp2.position[2] + separation_vector[2]
                    ]
                    
                    comp2.position = new_position
                    comp2.geometry = self._reposition_geometry(comp2.geometry, new_position)
                    
                    self.assembly_log.append(f"Resolved overlap between {comp1_name} and {comp2_name}")
    
    def _resolve_maintain_distance_constraint(
        self,
        components: Dict[str, ComponentResult],
        constraint: AssemblyConstraint
    ):
        """Maintain specific distance between components."""
        
        if len(constraint.components) < 2:
            return
        
        comp1_name, comp2_name = constraint.components[:2]
        comp1 = components[comp1_name]
        comp2 = components[comp2_name]
        
        target_distance = constraint.parameters.get('distance', 1.0)
        current_distance = distance_between_points(comp1.position, comp2.position)
        
        if abs(current_distance - target_distance) > self.tolerance:
            # Adjust comp2 position to maintain target distance
            direction = [
                comp2.position[0] - comp1.position[0],
                comp2.position[1] - comp1.position[1],
                comp2.position[2] - comp1.position[2]
            ]
            
            # Normalize direction
            length = math.sqrt(sum(d*d for d in direction))
            if length > 0:
                direction = [d/length for d in direction]
                
                new_position = [
                    comp1.position[0] + direction[0] * target_distance,
                    comp1.position[1] + direction[1] * target_distance,
                    comp1.position[2] + direction[2] * target_distance
                ]
                
                comp2.position = new_position
                comp2.geometry = self._reposition_geometry(comp2.geometry, new_position)
                
                self.assembly_log.append(f"Adjusted distance between {comp1_name} and {comp2_name}")
    
    def _resolve_keep_parallel_constraint(
        self,
        components: Dict[str, ComponentResult],
        constraint: AssemblyConstraint
    ):
        """Keep components parallel to each other."""
        # Simplified implementation - would require orientation tracking
        self.assembly_log.append("Keep parallel constraint not fully implemented")
    
    def _resolve_stay_within_bounds_constraint(
        self,
        components: Dict[str, ComponentResult],
        constraint: AssemblyConstraint
    ):
        """Keep components within specified bounds."""
        
        bounds = constraint.parameters.get('bounds', ((-10, -10, -10), (10, 10, 10)))
        min_bounds, max_bounds = bounds
        
        for comp_name in constraint.components:
            comp = components[comp_name]
            comp_bounds = self._get_component_bounds(comp)
            
            # Check if component is outside bounds
            adjustment = [0, 0, 0]
            
            for i in range(3):
                if comp_bounds[0][i] < min_bounds[i]:
                    adjustment[i] = min_bounds[i] - comp_bounds[0][i]
                elif comp_bounds[1][i] > max_bounds[i]:
                    adjustment[i] = max_bounds[i] - comp_bounds[1][i]
            
            if any(adj != 0 for adj in adjustment):
                new_position = [
                    comp.position[0] + adjustment[0],
                    comp.position[1] + adjustment[1],
                    comp.position[2] + adjustment[2]
                ]
                
                comp.position = new_position
                comp.geometry = self._reposition_geometry(comp.geometry, new_position)
                
                self.assembly_log.append(f"Adjusted {comp_name} to stay within bounds")
    
    # Helper methods
    def _get_component_bounds(self, component: ComponentResult) -> Tuple[Point, Point]:
        """Get bounding box of a component."""
        
        all_points = []
        
        if isinstance(component.geometry, list):
            if component.geometry and isinstance(component.geometry[0], tuple):
                # Single point list
                all_points = component.geometry
            else:
                # Multiple point lists
                for geom in component.geometry:
                    if isinstance(geom, list):
                        all_points.extend(geom)
        
        if not all_points:
            # Use position as single point
            pos = component.position
            return ((pos[0], pos[1], pos[2]), (pos[0], pos[1], pos[2]))
        
        return calculate_bounding_box(all_points)
    
    def _calculate_attachment_position(
        self,
        target_bounds: Tuple[Point, Point],
        attachment_point: str,
        side: str
    ) -> Point:
        """Calculate position for attachment based on target bounds and side."""
        
        min_pt, max_pt = target_bounds
        
        if side == 'top':
            y = max_pt[1]
            x = (min_pt[0] + max_pt[0]) / 2 if attachment_point == 'center' else min_pt[0]
            z = (min_pt[2] + max_pt[2]) / 2
        elif side == 'bottom':
            y = min_pt[1]
            x = (min_pt[0] + max_pt[0]) / 2 if attachment_point == 'center' else min_pt[0]
            z = (min_pt[2] + max_pt[2]) / 2
        elif side == 'left':
            x = min_pt[0]
            y = (min_pt[1] + max_pt[1]) / 2 if attachment_point == 'center' else min_pt[1]
            z = (min_pt[2] + max_pt[2]) / 2
        elif side == 'right':
            x = max_pt[0]
            y = (min_pt[1] + max_pt[1]) / 2 if attachment_point == 'center' else min_pt[1]
            z = (min_pt[2] + max_pt[2]) / 2
        else:  # center or unknown
            x = (min_pt[0] + max_pt[0]) / 2
            y = (min_pt[1] + max_pt[1]) / 2
            z = (min_pt[2] + max_pt[2]) / 2
        
        return (x, y, z)
    
    def _reposition_geometry(
        self,
        geometry: Union[PointList, List[PointList]],
        new_position: List[float]
    ) -> Union[PointList, List[PointList]]:
        """Reposition geometry to new position."""
        
        offset = (new_position[0], new_position[1], new_position[2])
        
        if isinstance(geometry, list) and geometry:
            if isinstance(geometry[0], tuple):
                # Single point list
                return translate_points(geometry, offset)
            else:
                # Multiple point lists
                return [translate_points(geom, offset) if isinstance(geom, list) else geom for geom in geometry]
        
        return geometry
    
    def _bounds_overlap(self, bounds1: Tuple[Point, Point], bounds2: Tuple[Point, Point]) -> bool:
        """Check if two bounding boxes overlap."""
        
        min1, max1 = bounds1
        min2, max2 = bounds2
        
        # Check for separation along each axis
        for i in range(3):
            if max1[i] < min2[i] or max2[i] < min1[i]:
                return False
        
        return True
    
    def _calculate_separation_vector(
        self,
        bounds1: Tuple[Point, Point],
        bounds2: Tuple[Point, Point],
        min_separation: float
    ) -> Tuple[float, float, float]:
        """Calculate vector to separate overlapping bounds."""
        
        min1, max1 = bounds1
        min2, max2 = bounds2
        
        # Calculate overlap on each axis
        overlaps = []
        for i in range(3):
            if max1[i] < min2[i] or max2[i] < min1[i]:
                overlaps.append(0)  # No overlap on this axis
            else:
                # Calculate minimum separation needed
                overlap = min(max1[i] - min2[i], max2[i] - min1[i])
                overlaps.append(overlap + min_separation)
        
        # Choose axis with minimum overlap for separation
        min_overlap_axis = overlaps.index(min(overlaps))
        separation = [0, 0, 0]
        separation[min_overlap_axis] = overlaps[min_overlap_axis]
        
        return tuple(separation)
    
    def _calculate_global_bounds(self, components: Dict[str, ComponentResult]) -> Tuple[Point, Point]:
        """Calculate global bounding box of all components."""
        
        all_bounds = []
        for comp in components.values():
            comp_bounds = self._get_component_bounds(comp)
            all_bounds.extend([comp_bounds[0], comp_bounds[1]])
        
        if not all_bounds:
            return ((0, 0, 0), (0, 0, 0))
        
        return calculate_bounding_box(all_bounds)
    
    def _relationship_applied_successfully(self, relationship: SpatialRelationship) -> bool:
        """Check if a relationship was applied successfully (simplified check)."""
        # This would check assembly log for success/failure messages
        return True  # Simplified for now
    
    def _check_constraint_violations(
        self,
        components: Dict[str, ComponentResult],
        constraints: List[AssemblyConstraint]
    ) -> List[str]:
        """Check for constraint violations in final assembly."""
        
        violations = []
        
        for constraint in constraints:
            if constraint.type == 'no_overlap':
                # Check for remaining overlaps
                for i, comp1_name in enumerate(constraint.components):
                    for comp2_name in constraint.components[i+1:]:
                        bounds1 = self._get_component_bounds(components[comp1_name])
                        bounds2 = self._get_component_bounds(components[comp2_name])
                        
                        if self._bounds_overlap(bounds1, bounds2):
                            violations.append(f"Overlap between {comp1_name} and {comp2_name}")
        
        return violations
    
    def _create_fallback_asset(
        self,
        components: List[ComponentResult],
        asset_name: str,
        error_message: str
    ) -> AssembledAsset:
        """Create fallback asset when assembly fails."""
        
        component_dict = {comp.name: comp for comp in components}
        
        return AssembledAsset(
            name=asset_name,
            components=component_dict,
            relationships=[],
            constraints=[],
            assembly_hierarchy={},
            global_bounds=self._calculate_global_bounds(component_dict),
            metadata={
                'error': error_message,
                'fallback': True,
                'component_count': len(components)
            }
        )

# Convenience function for external use
def assemble_components(
    components: List[ComponentResult],
    relationships: List[SpatialRelationship],
    constraints: Optional[List[AssemblyConstraint]] = None,
    asset_name: str = "assembled_asset"
) -> AssembledAsset:
    """
    Convenience function to assemble components.
    
    Args:
        components: List of component results from instruction executor
        relationships: Spatial relationships between components
        constraints: Optional assembly constraints
        asset_name: Name for the assembled asset
        
    Returns:
        Complete assembled asset
    """
    assembler = ComponentAssembler()
    return assembler.assemble_asset(components, relationships, constraints, asset_name)

if __name__ == "__main__":
    # Example usage demonstrating component assembly
    
    # Create sample components (normally from instruction_executor)
    sample_components = [
        ComponentResult(
            name="throne_seat",
            geometry=[(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)],  # Rectangle
            material="dark_wood",
            position=[0, 0, 0],
            dimensions={"width": 1.2, "height": 0.1},
            instances=1,
            metadata={"bounds": ((-0.6, -0.05, 0), (0.6, 0.05, 0))}
        ),
        ComponentResult(
            name="throne_back",
            geometry=[(0, 0, 0), (1, 0, 0), (1, 2, 0), (0, 2, 0)],  # Tall rectangle
            material="dark_wood",
            position=[0, 0, 0],
            dimensions={"width": 1.2, "height": 1.8},
            instances=1,
            metadata={"bounds": ((-0.6, 0, 0), (0.6, 1.8, 0))}
        ),
        ComponentResult(
            name="red_cushion",
            geometry=[(0, 0, 0), (0.8, 0, 0), (0.8, 0.8, 0), (0, 0.8, 0)],  # Square
            material="red_velvet",
            position=[0, 0, 0],
            dimensions={"width": 0.8, "height": 0.2},
            instances=1,
            metadata={"bounds": ((-0.4, 0, 0), (0.4, 0.2, 0))}
        ),
        ComponentResult(
            name="golden_studs",
            geometry=[(0, 0, 0), (0.1, 0, 0), (0.1, 0.1, 0), (0, 0.1, 0)],  # Small square
            material="gold",
            position=[0, 0, 0],
            dimensions={"radius": 0.03},
            instances=12,
            metadata={"bounds": ((-0.03, -0.03, 0), (0.03, 0.03, 0))}
        )
    ]
    
    # Define spatial relationships
    sample_relationships = [
        SpatialRelationship(
            type="attach_to",
            source_component="throne_back",
            target_component="throne_seat",
            parameters={
                "attachment_point": "center",
                "side": "back",
                "offset": [0, 0, -0.5]
            }
        ),
        SpatialRelationship(
            type="attach_to",
            source_component="red_cushion",
            target_component="throne_seat",
            parameters={
                "attachment_point": "center",
                "side": "top",
                "offset": [0, 0.1, 0]
            }
        ),
        SpatialRelationship(
            type="distribute_along",
            source_component="golden_studs",
            target_component="throne_back",
            parameters={
                "type": "edge",
                "count": 12,
                "spacing": 0.3
            }
        )
    ]
    
    # Define assembly constraints
    sample_constraints = [
        AssemblyConstraint(
            type="no_overlap",
            components=["throne_seat", "throne_back", "red_cushion"],
            parameters={"min_separation": 0.01}
        ),
        AssemblyConstraint(
            type="stay_within_bounds",
            components=["throne_seat", "throne_back", "red_cushion", "golden_studs"],
            parameters={"bounds": ((-5, -5, -5), (5, 5, 5))}
        )
    ]
    
    # Assemble the throne
    assembled_throne = assemble_components(
        components=sample_components,
        relationships=sample_relationships,
        constraints=sample_constraints,
        asset_name="Royal_Throne"
    )
    
    # Print assembly results
    print(f"Assembled Asset: {assembled_throne.name}")
    print(f"Components: {len(assembled_throne.components)}")
    print(f"Relationships Applied: {assembled_throne.metadata['successful_relationships']}")
    print(f"Constraint Violations: {len(assembled_throne.metadata['constraint_violations'])}")
    print(f"Global Bounds: {assembled_throne.global_bounds}")
    print(f"Assembly Log: {len(assembled_throne.metadata['assembly_log'])} entries")
    
    for log_entry in assembled_throne.metadata['assembly_log']:
        print(f"  - {log_entry}")
    
    print("\nComponent Positions:")
    for name, component in assembled_throne.components.items():
        print(f"  {name}: {component.position}")
        
    print(f"\nHierarchy: {assembled_throne.assembly_hierarchy}")