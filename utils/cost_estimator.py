def calculate_costs(inputs, recommended_material):
    """
    Computes material, hardware, labor, total cost, and selling price.
    """
    desk_width = float(inputs['preferred_desk_width'])
    desk_depth = 2.0  # feet
    surface_area_sqft = desk_width * desk_depth
    
    # Add surface area for shelves & drawers
    shelves = int(inputs.get('num_shelves', 0))
    drawers = int(inputs.get('num_drawers', 0))
    surface_area_sqft += (shelves * 1.5) + (drawers * 2.0)

    # Base Material Rates per sq ft
    material_rates = {
        'Plywood': 18.0,
        'HDF': 14.0,
        'Solid Wood': 45.0,
        'Steel': 35.0,
        'Aluminium': 40.0
    }
    
    # Match material keyword
    unit_rate = 20.0  # default
    for mat, rate in material_rates.items():
        if mat.lower() in recommended_material.lower():
            unit_rate = rate
            break

    material_cost = round(surface_area_sqft * unit_rate, 2)
    
    # Hardware Cost (Brackets, Hinges, Slides, Screws)
    base_hardware = 35.0
    hardware_cost = round(base_hardware + (drawers * 12.0) + (shelves * 5.0), 2)
    
    # Labor Cost (~35% of combined material and hardware)
    labour_cost = round((material_cost + hardware_cost) * 0.35, 2)
    
    # Total Manufacturing & Selling Price
    total_mfg_cost = round(material_cost + hardware_cost + labour_cost, 2)
    estimated_selling_price = round(total_mfg_cost * 1.30, 2)  # 30% margin

    return {
        'material_cost': material_cost,
        'hardware_cost': hardware_cost,
        'labour_cost': labour_cost,
        'total_manufacturing_cost': total_mfg_cost,
        'estimated_selling_price': estimated_selling_price
    }