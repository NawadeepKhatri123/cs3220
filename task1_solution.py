# --- IMPORTS ---
# Make sure all necessary functions from your src folder are available.
# These should be imported in the cells above in your notebook, 
# but we'll re-import them here for a standalone script.
try:
    from src.CSPclass import CSPBasic
    from src.utils import parse_neighbors, different_values_constraint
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
    print("Please install it: pip install pyvis webbrowser")
    exit()

print("--- Task 1: Exams Schedule ---")

# === 1. Develop CSP Implementation (5 points) ===

# 1. Variables: The 7 courses
variables = ['A', 'B', 'C', 'D', 'E', 'F', 'G']
days = ['Mon', 'Tue', 'Wed']

# 2. Domains: The allowed days for each course
domains = {
    'A': days.copy(), # Algorithms I
    'B': ['Tue'],                 # Intro to File/DB
    'C': days.copy(), # Prac Prog Methodology
    'D': days.copy(), # Comp Org & Arch
    'E': days.copy(), # Linear Algebra
    'F': ['Wed'],                 # Applied Stats
    'G': days.copy()  # Operating Systems
}

# 3. Neighbors: Based on the graph, every course is connected to every other.
neighbor_string = (
    'A: B C D E F G; '
    'B: C D E F G; '
    'C: D E F G; '
    'D: E F G; '
    'E: F G; '
    'F: G'
)
neighbors = parse_neighbors(neighbor_string)

# 4. Constraint Function: Neighbors must have different exam days.
constraints = different_values_constraint

# 5. Instantiate the CSP
exam_csp = CSPBasic(variables=variables, domains=domains, neighbors=neighbors, constraints=constraints)

print("\n--- 1. CSP Implementation Created ---")
print(f"Variables: {exam_csp.variables}")
print(f"Initial Domains: {exam_csp.domains}")


# === 2. Apply AC-3 and Output Resulting Domains (5 points) ===

print("\n--- 2. Applying AC-3 Algorithm ---")
# This is the "thinking" part. We call the AC3 function from src.algorithms
# It modifies exam_csp.curr_domains in place.
success, arc_count = AC3(exam_csp)

print(f"AC-3 completed successfully: {success}")
print(f"Total arcs processed: {arc_count}")

# Now we print the *results* from the object, not hardcoded values
print("\n--- Resulting Domains after AC-3 (Requested) ---")
print(f"Practical Programming Methodology (C): {exam_csp.curr_domains['C']}")
print(f"Computer Organization and Architecture I (D): {exam_csp.curr_domains['D']}")
print(f"Linear Algebra I (E): {exam_csp.curr_domains['E']}")


# === 3. Create Visualizations (2 points) ===
print("\n--- 3. Generating Visualization Files ---")

# Helper function to get node titles for visualization
def get_node_titles(csp_obj, use_initial_domains=False):
    # Use initial domains if True, otherwise use the (pruned) current domains
    domain_source = csp_obj.domains if use_initial_domains else csp_obj.curr_domains
    titles = {}
    colors = {}
    for var in csp_obj.variables:
        # Use .get() to avoid errors if a var was somehow missed
        domain = domain_source.get(var, []) 
        
        # Create the hover-text (title)
        if len(domain) == 1:
            titles[var] = f"<b>{var}</b>: {domain[0]}"
            colors[var] = "#F0E68C" # Khaki/Yellow for fixed
        else:
            titles[var] = f"<b>{var}</b>: {', '.join(domain)}"
            colors[var] = "#ADD8E6" # Lightblue for variable
            
    return titles, colors

# Helper function to build and save a network graph
def build_and_save_network(csp_obj, filename, title, use_initial_domains=False):
    net = Network(height="600px", width="100%", bgcolor="#222222", font_color="white", heading=title)
    
    node_titles, node_colors = get_node_titles(csp_obj, use_initial_domains)
    
    # Add nodes
    for var in csp_obj.variables:
        net.add_node(var, label=var, title=node_titles[var], color=node_colors[var], size=25)
        
    # Add edges (all are distinct value constraints)
    added_edges = set()
    for var_from in csp_obj.neighbors:
        for var_to in csp_obj.neighbors[var_from]:
            # Ensure we only add each edge once
            if (var_to, var_from) not in added_edges:
                net.add_edge(var_from, var_to, color="#FF6347", title="Must be different")
                added_edges.add((var_from, var_to))
                
    net.toggle_physics(True)
    # Using a layout that works well for complete graphs
    net.set_options("""
    var options = {
      "nodes": {
        "font": { "size": 18, "color": "white" }
      },
      "edges": {
        "color": { "inherit": false },
        "smooth": false
      },
      "physics": {
        "enabled": true,
        "solver": "forceAtlas2Based",
        "forceAtlas2Based": {
          "springLength": 120,
          "avoidOverlap": 0.3
        }
      }
    }
    """)
    
    # Save the file
    net.save_graph(filename)
    print(f"Successfully generated: {filename}")
    
    # Try to open the file automatically in your browser
    try:
        # *** THIS IS THE CORRECTED LINE ***
        webbrowser.open('file://' + os.path.realpath(filename))
    except Exception as e:
        print(f"Could not auto-open browser: {e}")

# --- Generate the two required HTML files ---

# Visualization 1: Original CSP
build_and_save_network(
    exam_csp, 
    "exams_schedule_original.html", 
    "Task 1: Exam Schedule CSP - Initial Domains", 
    use_initial_domains=True
)

# Visualization 2: CSP after AC-3
build_and_save_network(
    exam_csp, 
    "exams_schedule_ac3.html", 
    "Task 1: Exam Schedule CSP - After AC-3", 
    use_initial_domains=False
)

print("\n--- Task 1 Complete ---")
