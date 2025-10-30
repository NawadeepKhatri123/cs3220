# --- IMPORTS ---
try:
    from src.CSPclass import CSPBasic
    from src.utils import different_values_constraint
    from src.algorithms import AC3
except ImportError:
    print("Error: Could not import from 'src' folder.")
    print("Make sure this script is in the same directory as the 'src' folder.")
    exit()

try:
    from pyvis.network import Network
    import webbrowser
    import os
except ImportError:
    print("Error: 'pyvis' or 'webbrowser' not found.")
    print("Please install it: pip install pyvis")
    exit()

print("--- Task 2: Asterisk Sudoku ---")

# === Helper Functions for Building the CSP ===

def cross(A, B):
    """Cross product of elements in A and elements in B."""
    return [a + b for a in A for b in B]

def build_asterisk_csp():
    """Builds and returns the CSP object for the Asterisk Sudoku puzzle."""
    
    ROWS = 'ABCDEFGHI'
    COLS = '123456789'
    DIGITS = '123456789'
    
    # 1. Variables: 81 cells, e.g., 'A1', 'A2'... 'I9'
    variables = cross(ROWS, COLS)

    # 2. Domains:
    # Start with all cells having the full domain
    domains = {cell: list(DIGITS) for cell in variables}
    
    # Apply the "givens" (pre-filled numbers) from the image '1.png'
    givens = {
        'A4': '7', 'A6': '2',
        'B1': '8', 'B5': '9', 'B9': '4',
        'C2': '6', 'C3': '4', 'C7': '1', 'C8': '3',
        'D3': '9', 'D4': '5', 'D6': '8', 'D7': '6',
        'E5': '1',
        'F3': '6', 'F4': '4', 'F6': '3', 'F7': '7',
        'G2': '9', 'G3': '7', 'G7': '5', 'G8': '2',
        'H1': '1', 'H5': '8', 'H9': '3',
        'I4': '3', 'I6': '6'
    }
    
    # Update domains with givens (domain is just the single given number)
    for cell, value in givens.items():
        domains[cell] = [value]

    # 3. Neighbors & Constraints:
    # A "unit" is a set of cells that must all be different.
    
    # Row units (e.g., ['A1', 'A2', ..., 'A9'])
    row_units = [cross(r, COLS) for r in ROWS]
    
    # Column units (e.g., ['A1', 'B1', ..., 'I1'])
    col_units = [cross(ROWS, c) for c in COLS]
    
    # Box units (e.g., ['A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3'])
    ROW_GROUPS = ('ABC', 'DEF', 'GHI')
    COL_GROUPS = ('123', '456', '789')
    box_units = [cross(rg, cg) for rg in ROW_GROUPS for cg in COL_GROUPS]
    
    # Asterisk unit (the 9 shaded cells)
    asterisk_unit = [
        'B2', 'B5', 'B8',
        'D4', 'D6',
        'E5',
        'F4', 'F6',
        'H2', 'H8'
    ]
    
    # Combine all units into one list
    unit_list = row_units + col_units + box_units + [asterisk_unit]
    
    # Build the neighbors dictionary:
    # For any cell, its neighbors are all other cells in any unit it belongs to.
    neighbors = {}
    for cell in variables:
        cell_neighbors = set()
        for unit in unit_list:
            if cell in unit:
                for peer in unit:
                    if peer != cell:
                        cell_neighbors.add(peer)
        neighbors[cell] = list(cell_neighbors)

    # 4. Constraint Function: Neighbors must be different
    constraints = different_values_constraint
    
    # 5. Instantiate and return the CSP
    csp = CSPBasic(variables=variables, domains=domains, neighbors=neighbors, constraints=constraints)
    
    # Return the unit list and givens as well, for visualization
    return csp, unit_list, givens

# Helper function for grid visualization (in terminal)
def print_sudoku_grid(domain_dict):
    """Prints the Sudoku grid based on the current domains."""
    print("-" * 25)
    for r in 'ABCDEFGHI':
        line = ""
        for c in '123456789':
            cell = r + c
            domain = domain_dict.get(cell, [])
            if len(domain) == 1:
                line += domain[0] + " "
            else:
                line += ". " # Use '.' for unsolved cells
            if c in '36':
                line += "| "
        print(line)
        if r in 'CF':
            print("------+-------+------")
    print("-" * 25)

# Helper function for pyvis visualization
def build_and_save_sudoku_network(csp_obj, unit_list, givens, filename, title, use_initial_domains=False):
    """Builds and saves a pyvis graph for the Sudoku CSP."""
    net = Network(height="800px", width="100%", bgcolor="#222222", font_color="white", heading=title)
    
    domain_source = csp_obj.domains if use_initial_domains else csp_obj.curr_domains
    
    # Set up nodes with titles and colors
    nodes = list(csp_obj.variables)
    titles = {}
    colors = {}
    for cell in nodes:
        domain = domain_source.get(cell, [])
        if cell in givens:
            titles[cell] = f"<b>{cell} (Given)</b>: {domain[0]}"
            colors[cell] = "#F0E68C" # Khaki/Yellow for givens
        elif len(domain) == 1:
            titles[cell] = f"<b>{cell} (Solved)</b>: {domain[0]}"
            colors[cell] = "#90EE90" # LightGreen for solved
        else:
            titles[cell] = f"<b>{cell}</b>: {', '.join(domain)}"
            colors[cell] = "#ADD8E6" # LightBlue for variable
    
    # Define grid coordinates
    ROWS = 'ABCDEFGHI'
    COLS = '123456789'
    x_coords = {cell: (int(cell[1])-1) * 60 for cell in nodes}
    y_coords = {cell: ROWS.index(cell[0]) * 60 for cell in nodes}

    for cell in nodes:
        net.add_node(cell, label=cell, title=titles[cell], color=colors[cell], size=15, x=x_coords[cell], y=y_coords[cell])
        
    # Add color-coded edges for constraints
    edge_colors = {
        'row': 'red',
        'col': 'blue',
        'box': 'green',
        'asterisk': 'purple'
    }
    
    added_edges = set()
    for unit in unit_list:
        # Determine color
        color = 'gray' # default, should be overridden
        if unit[0][0] == unit[1][0]: # Row
            color = edge_colors['row']
        elif unit[0][1] == unit[1][1]: # Col
            color = edge_colors['col']
        elif unit == unit_list[-1]: # Asterisk (must be last in list)
            color = edge_colors['asterisk']
        else: # Box
            color = edge_colors['box']

        # Add edges for this unit
        for i in range(len(unit)):
            for j in range(i + 1, len(unit)):
                var_from, var_to = unit[i], unit[j]
                # Ensure we only add each edge once (using sorted tuple for key)
                edge_key = tuple(sorted((var_from, var_to)))
                if edge_key not in added_edges:
                    net.add_edge(var_from, var_to, color=color, physics=False, title="Must be different")
                    added_edges.add(edge_key)

    net.toggle_physics(False) # Turn off physics for grid layout
    net.set_options("""
    var options = {
      "nodes": {
        "font": { "size": 14, "color": "white" }
      },
      "edges": {
        "color": { "inherit": false },
        "smooth": false
      },
      "physics": { "enabled": false }
    }
    """)
    
    net.show(filename, notebook=False)
    print(f"Successfully generated visualization: {filename}")
    try:
        webbrowser.open('file://' + os.path.realpath(filename))
    except Exception as e:
        print(f"Could not auto-open browser: {e}")


# === 1. Develop CSP Implementation (15 points) ===
print("--- 1. Building Asterisk Sudoku CSP ---")
asterisk_csp, all_units, given_cells = build_asterisk_csp()
print("CSP Created.")
print(f"Total variables: {len(asterisk_csp.variables)}")
print(f"Total constraints (arcs): {sum(len(v) for v in asterisk_csp.neighbors.values()) // 2}")

# === 3. Create Visualization 1: Original CSP (3 points) ===
print("\n--- 3a. Generating Original CSP Visualization (Pre-AC-3) ---")
print_sudoku_grid(asterisk_csp.domains)
build_and_save_sudoku_network(
    asterisk_csp, 
    all_units,
    given_cells,
    "asterisk_original.html", 
    "Task 2: Asterisk Sudoku - Initial Domains (Pre-AC-3)", 
    use_initial_domains=True
)

# === 2. Apply AC-3 and Output Resulting Domains (5 points) ===
print("\n--- 2. Applying AC-3 Algorithm ---")
success, arc_count = AC3(asterisk_csp)
print(f"AC-3 completed successfully: {success}")
print(f"Total arcs processed: {arc_count}")

print("\n--- Resulting Domains for all cells (Post-AC-3) ---")
print_sudoku_grid(asterisk_csp.curr_domains)

# === 3. Create Visualization 2: Post-AC-3 CSP (3 points) ===
print("\n--- 3b. Generating Post-AC-3 Visualization ---")
build_and_save_sudoku_network(
    asterisk_csp, 
    all_units,
    given_cells,
    "asterisk_ac3.html", 
    "Task 2: Asterisk Sudoku - Final Domains (Post-AC-3)", 
    use_initial_domains=False
)

print("\n--- Task 2 Complete ---")
