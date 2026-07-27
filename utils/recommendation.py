def generate_recommendation(inputs):
    """
    inputs dictionary contains:
    room_length, room_width, available_wall_space, budget, 
    material_preference, num_shelves, num_drawers, max_weight_capacity
    """
    room_area = float(inputs['room_length']) * float(inputs['room_width'])
    wall_space = float(inputs['available_wall_space'])
    desk_width = float(inputs['preferred_desk_width'])
    desk_depth = 2.0  # standard desk depth in feet
    desk_area = desk_width * desk_depth
    budget = float(inputs['budget'])
    
    # 1. Determine Desk Type & Folding Mechanism
    if room_area < 80 or budget < 150:
        desk_type = "Wall-Mounted Drop-Leaf Foldable Desk"
        folding_mechanism = "Wall-Mounted Heavy Duty Brackets"
    elif room_area < 150 or budget < 350:
        desk_type = "Foldable Leg Cabinet-Integrated Desk"
        folding_mechanism = "Foldable Locking Legs"
    else:
        desk_type = "Premium Convertible Wall-Cabinet Workstation"
        folding_mechanism = "Hydraulic / Gas Strut Assisted Fold"

    # 2. Material Logic
    mat_pref = inputs.get('material_preference', 'Plywood').title()
    if budget < 100:
        recommended_material = "Plywood (Commercial Grade)"
    elif budget < 250:
        recommended_material = "High-Density Fiberboard (HDF) / Engineered Wood"
    elif mat_pref in ['Solid Wood', 'Steel', 'Aluminium']:
        recommended_material = f"{mat_pref} (Reinforced Frame)"
    else:
        recommended_material = "Plywood (BWP Premium Marine Grade)"

    # 3. Calculate Space Saved Percentage
    # Percentage of available wall/floor space freed when desk is folded up
    if wall_space > 0:
        space_saved_pct = round(min((desk_area / wall_space) * 100, 85.0), 1)
    else:
        space_saved_pct = 45.0

    # 4. Advantages List
    advantages = [
        f"Frees up to {space_saved_pct}% of floor space when folded away.",
        f"Ergonomically aligned for user height of {inputs['user_height']} cm.",
        f"Custom engineered for {recommended_material} strength requirements."
    ]
    if int(inputs.get('num_shelves', 0)) > 0:
        advantages.append("Includes overhead vertical storage to maximize utility without expanding footprint.")

    return {
        'desk_type': desk_type,
        'folding_mechanism': folding_mechanism,
        'recommended_material': recommended_material,
        'space_saved_pct': space_saved_pct,
        'advantages': advantages
    }
