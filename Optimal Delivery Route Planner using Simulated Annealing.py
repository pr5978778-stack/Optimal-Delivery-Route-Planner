import math
import random
import numpy as np
import time
import matplotlib.pyplot as plt # Import for plotting

# 1. City Class and Distance Function (Unchanged)
class City:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def distance(self, city):
        """Calculate Euclidean distance between two cities."""
        return math.sqrt((self.x - city.x)**2 + (self.y - city.y)**2)

# 2. Tour Class and Cost Function (Unchanged)
class Tour:
    def __init__(self, cities):
        self.cities = cities
        self.distance = self.get_distance()

    def get_distance(self):
        """Calculates the total distance of the current tour."""
        total_distance = 0
        for i in range(len(self.cities)):
            start_city = self.cities[i]
            # Next city, wrapping around to the first city for the last leg
            end_city = self.cities[(i + 1) % len(self.cities)] 
            total_distance += start_city.distance(end_city)
        return total_distance
    
    def create_neighbor(self):
        """Creates a neighboring tour by swapping two random cities."""
        new_cities = self.cities[:]
        i, j = random.sample(range(len(new_cities)), 2)
        new_cities[i], new_cities[j] = new_cities[j], new_cities[i]
        return Tour(new_cities)

# 3. Simulated Annealing Algorithm Function (Unchanged)
def simulated_annealing(cities, initial_temp=1000.0, cooling_rate=0.999):
    random.shuffle(cities)
    current_tour = Tour(cities)
    best_tour = current_tour
    
    temp = initial_temp
    iteration = 0
    
    start_time = time.time()
    
    while temp > 0.001: 
        neighbor_tour = current_tour.create_neighbor()
        delta_cost = neighbor_tour.distance - current_tour.distance
        
        if delta_cost < 0:
            current_tour = neighbor_tour
        else:
            if random.random() < math.exp(-delta_cost / temp):
                current_tour = neighbor_tour

        if current_tour.distance < best_tour.distance:
            best_tour = current_tour
            
        temp *= cooling_rate
        iteration += 1
        
    end_time = time.time()
    return best_tour, iteration, (end_time - start_time)

# 4. Matplotlib Visualization Function
def plot_tour_mpl(tour, title="Tour Visualization", show_plot=True):
    """
    Visualizes the given tour using Matplotlib.
    Connects cities in the order of the tour and marks start/end points.
    """
    plt.figure(figsize=(8, 8))
    
    # Extract coordinates
    x_coords = [city.x for city in tour.cities]
    y_coords = [city.y for city in tour.cities]
    
    # Connect the tour (last city connects back to first)
    plt.plot(x_coords + [x_coords[0]], y_coords + [y_coords[0]], 'o-', color='blue', markersize=8, linewidth=1, alpha=0.7)
    
    # Mark cities with their index
    for i, city in enumerate(tour.cities):
        plt.text(city.x, city.y + 5, str(i), color='red', fontsize=10, ha='center')
        
    # Mark start and end points explicitly
    plt.plot(x_coords[0], y_coords[0], 's', color='green', markersize=10, label='Start/End (City 0)', zorder=5) # Square for start/end
    
    plt.title(title)
    plt.xlabel("X-coordinate")
    plt.ylabel("Y-coordinate")
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.axis('equal') # Ensure aspect ratio is equal
    
    if show_plot:
        plt.show()

# 5. User Interaction Execution Block (Modified for Matplotlib)
if __name__ == '__main__':
    random.seed(42) # Ensure reproducible randomness
    cities_list = []
    
    print("--- 🚚 Interactive Simulated Annealing Route Planner (TSP) ---")
    print("This tool finds the shortest closed-loop route between delivery points.")
    
    # --- User Input Loop ---
    while True:
        try:
            mode = input("\nChoose input mode: (1) Random Cities or (2) Manual Coordinates? (1/2): ")
            
            if mode == '1':
                num_cities = int(input("Enter the number of random delivery points (e.g., 10-20): "))
                if num_cities < 3:
                     print("Please enter at least 3 cities.")
                     continue
                # Generate random cities in a 0-200 grid
                cities_list = [City(random.randint(0, 200), random.randint(0, 200)) for _ in range(num_cities)]
                break
                
            elif mode == '2':
                print("Enter coordinates (X, Y) one pair at a time. Type 'done' to finish.")
                while True:
                    user_input = input(f"Enter coordinates for City {len(cities_list)} (e.g., 50,120) or 'done': ")
                    if user_input.lower() == 'done':
                        if len(cities_list) < 3:
                            print("Need at least 3 cities to form a loop. Please continue entering coordinates.")
                            continue
                        break
                    
                    try:
                        x_str, y_str = user_input.split(',')
                        x = int(x_str.strip())
                        y = int(y_str.strip())
                        cities_list.append(City(x, y))
                    except ValueError:
                        print("Invalid format. Please enter as 'X,Y' (e.g., 50,120).")
                if len(cities_list) >= 3:
                    break
            else:
                print("Invalid choice. Please enter '1' or '2'.")
                
        except ValueError:
            print("Invalid number entered.")


    # --- Execution and Output ---
    
    # Initial random tour visualization and distance
    initial_tour = Tour(cities_list[:])
    initial_distance = initial_tour.distance
    
    print("\n[INFO] Initializing optimization...")
    # Plot initial random tour using matplotlib
    plot_tour_mpl(initial_tour, title=f"Initial Random Tour (Distance: {initial_distance:.2f})")
    
    print(f"Initial Random Tour Distance: {initial_distance:.2f} units")
    print("-" * 40)

    # Run Simulated Annealing
    optimized_tour, iterations, run_time = simulated_annealing(cities_list, 
                                                     initial_temp=1000.0, 
                                                     cooling_rate=0.999)

    final_distance = optimized_tour.distance
    improvement = (initial_distance - final_distance) / initial_distance * 100
    
    print("\n✅ OPTIMIZATION COMPLETE")
    print(f"Total Cities: {len(cities_list)}")
    print(f"Total Iterations: {iterations}")
    print(f"Runtime: {run_time:.4f} seconds")
    print("-" * 40)
    print(f"**Initial Tour Distance:** {initial_distance:.2f} units")
    print(f"**Final Optimized Distance:** {final_distance:.2f} units")
    print(f"**Total Improvement:** {improvement:.2f}%")
    print("-" * 40)

    # Print Optimized Route (Order of visit)
    print("Optimized Route Order (by City Index):")
    # We rely on the index in the cities_list for the original order
    # and then map the optimized_tour.cities back to those original indices
    original_city_indices = [cities_list.index(city_in_tour) for city_in_tour in optimized_tour.cities]
    print(" -> ".join(map(str, original_city_indices)))
    
    # Plot optimized tour using matplotlib
    plot_tour_mpl(optimized_tour, title=f"Optimized Tour (Distance: {final_distance:.2f})")