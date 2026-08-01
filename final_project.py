import tkinter as tk

class Grid:
    def __init__(self):
        self.rows = 15
        self.cols = 15
        self.depot = (0, 0)  

        
        self.no_fly_zones = set([
            (1, 2), (1, 3), (1, 4),
            (2, 7), (2, 8), (2, 9),
            (3, 1), (3, 5), (3, 11),
            (4, 4), (4, 10), (4, 13),
            (5, 2), (5, 6), (5, 12),
            (6, 3), (6, 8), (6, 14),
            (7, 1), (7, 5), (7, 9),
            (8, 2), (8, 7), (8, 13),
            (9, 4), (9, 10), (9, 14),
            (10, 3), (10, 6), (11, 8)
        ])

        self.delivery_addresses = [
            (2, 14),
            (5, 10),
            (7, 13),
            (10, 2),
            (12, 7),
            (14, 14),
            (13, 1),
            (8, 11),
            (11, 5),
            (14, 9)
        ]

        self.delivery_map = {
            pos: i + 1 for i, pos in enumerate(self.delivery_addresses)
        }

    def is_valid(self, row, col):
        return 0 <= row < self.rows and 0 <= col < self.cols

    def is_no_fly(self, row, col):
        return (row, col) in self.no_fly_zones

    def is_walkable(self, row, col):
        return self.is_valid(row, col) and not self.is_no_fly(row, col)

    def get_neighbors(self, row, col):
        if not self.is_valid(row, col):
            return []

        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        neighbors = []

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if self.is_walkable(nr, nc):
                neighbors.append((nr, nc))

        return neighbors

    def display_grid(self):
        print("\n  ============ 15x15 DELIVERY GRID ============")

        # طباعة الأعمدة
        print("   ", end="")
        for c in range(self.cols):
            print(f"{c:3}", end="")
        print()

        # طباعة الصفوف
        for r in range(self.rows):
            print(f"{r:2} ", end="")
            for c in range(self.cols):
                if (r, c) == self.depot:
                    print(" D ", end="")
                elif (r, c) in self.no_fly_zones:
                    print(" X ", end="")
                elif (r, c) in self.delivery_map:
                    print(f"{self.delivery_map[(r, c)]:2}", end="")
                else:
                    print(" . ", end="")
            print()


        print("\nLegend: D=Depot  X=No-Fly  1-10=Delivery  .=Free")
        print(f"Total No-Fly Zones : {len(self.no_fly_zones)}")
        print(f"Total Deliveries   : {len(self.delivery_addresses)}")
       


class algorithm:
    def __init__(self, grid):
        self.grid = grid

    def manhattan(self, node, goal):
        # h(n) 
        return abs(node[0] - goal[0]) + abs(node[1] - goal[1])

    def path_f_cost(self, path, goal):
        # g_(cost)
        g_cost = len(path) - 1
        # heuristic 
        last_node = path[-1]
        h_cost = self.manhattan(last_node, goal)
        return g_cost + h_cost

    def a_star(self, start, goal):
        visited = []    # الي عدي عليهم قبل كده
        queue = [[start]]        
        nodes_expanded = 0

        while queue:
            
            queue.sort(key=lambda path: self.path_f_cost(path, goal))

            path = queue.pop(0)
            node = path[-1]

            if node in visited:
                continue

            visited.append(node)
            nodes_expanded += 1

            if node == goal:
                return {
                    "path"          : path,
                    "path_length"   : len(path) - 1,
                    "nodes_expanded": nodes_expanded
                }

            neighbors = self.grid.get_neighbors(node[0], node[1])
            for neighbor in neighbors:
                new_path = path.copy()
                new_path.append(neighbor)
                queue.append(new_path)

        return None  #لو مالاقاش طريق

    def count_no_fly_avoided(self, path):
        no_fly_near = []
        for node in path:
            r, c = node
            for nr, nc in[(r-1, c), (r+1, c), (r, c-1), (r, c+1)]:
                if (nr, nc) in self.grid.no_fly_zones:
                    if (nr, nc) not in no_fly_near:
                        no_fly_near.append((nr, nc))
        return len(no_fly_near)




class DeliveryManager:
    def __init__(self, grid, planner):
        self.grid       = grid
        self.planner    = planner
        self.deliveries = []

    def run_all_deliveries(self):
        print("\n" + "=" * 55)
        print("   RUNNING 10 DELIVERIES  DEPOT (0,0) -> EACH ADDRESS")
        print("=" * 55)

        for i in range(len(self.grid.delivery_addresses)):
            address = self.grid.delivery_addresses[i]
            print(f"\n>> Delivery {i+1}: (0,0) -> {address}")

            result = self.planner.a_star(self.grid.depot, address)

            if result:
                avoided = self.planner.count_no_fly_avoided(result["path"])
                info = {
                    "delivery_num"  : i + 1,
                    "destination"   : address,
                    "path"          : result["path"],
                    "path_length"   : result["path_length"],
                    "nodes_expanded": result["nodes_expanded"],
                    "no_fly_avoided": avoided,
                    "status"        : "SUCCESS"
                }
                print(f"   Path Length    : {result['path_length']}")
                print(f"   Nodes Expanded : {result['nodes_expanded']}")
                print(f"   No-Fly Avoided : {avoided}")
            else:
                info = {
                    "delivery_num"  : i + 1,
                    "destination"   : address,
                    "path"          : [],
                    "path_length"   : 0,
                    "nodes_expanded": 0,
                    "no_fly_avoided": 0,
                    "status"        : "FAILED"
                }
                print("   !! No path found")

            self.deliveries.append(info)

        print("\n" + "=" * 55)
        print(f"   DONE: {len(self.deliveries)} deliveries processed")
        print("=" * 55)

    def get_total_distance(self):
        total = 0
        for d in self.deliveries:
            total += d["path_length"]
        return total

    def get_deliveries(self):
        return self.deliveries



class StatisticsReporter:
    def __init__(self, manager):
        self.manager = manager

    def print_all_path_coordinates(self):
        
        print("\n" + "=" * 55)
        print("   (1) PATH COORDINATES FOR EACH DELIVERY")
        print("=" * 55)
        for d in self.manager.get_deliveries():
            print(f"\nDelivery {d['delivery_num']} -> {d['destination']}:")
            print(f"  {d['path']}")

    def print_summary_table(self):
        deliveries = self.manager.get_deliveries()

        total_distance = 0
        total_nodes    = 0
        total_avoided  = 0
        successful     = 0

        for d in deliveries:
            total_distance += d["path_length"]
            total_nodes    += d["nodes_expanded"]
            total_avoided  += d["no_fly_avoided"]
            if d["status"] == "SUCCESS":
                successful += 1

        print("\n" + "=" * 80)
        print("              DELIVERY SUMMARY TABLE - ALL 10 DELIVERIES")
        print("=" * 80)
        print(f"{'#':<5} {'Destination':<14} {'Path Len':^10} "
              f"{'Nodes Exp':^12} {'No-Fly Avoid':^14} {'Status':^9}")
        print("-" * 80)

        for d in deliveries:
            print(f"{d['delivery_num']:<5} "
                  f"{str(d['destination']):<14} "
                  f"{d['path_length']:^10} "
                  f"{d['nodes_expanded']:^12} "
                  f"{d['no_fly_avoided']:^14} "
                  f"{d['status']:^9}")

        print("=" * 80)
        print(f"\n (2) Path Length per Delivery       -> see table above")
        print(f" (3) Total Combined Flight Distance -> {total_distance} steps")
        print(f" (4) No-Fly Zones Avoided (total)  -> {total_avoided}")
        print(f" (5) Nodes Expanded (total)         -> {total_nodes}")
        print(f"\n     Successful Deliveries          : {successful}/10")
        if len(deliveries) > 0:
            print(f"     Average Path Length            : "
                  f"{total_distance / len(deliveries):.1f} steps")
            print(f"     Average Nodes Expanded         : "
                  f"{total_nodes / len(deliveries):.1f}")
        print("=" * 80)




class GUI:
    def __init__(self, grid, manager):
        self.grid      = grid
        self.manager   = manager
        self.cell      = 40
        self.current   = 0
        self.anim_path = []
        self.anim_step = 0
        self.anim_id   = None

        self.C_EMPTY = "#FFFFFF"
        self.C_NOFLY = "#FF4444"
        self.C_DEPOT = "#FFD700"
        self.C_ADDR  = "#4488FF"
        self.C_PATH  = "#44CC44"
        self.C_DRONE = "#FF6600"

        self.root = tk.Tk()
        self.root.title("Drone Path Planner - A*")
        self.root.resizable(False, False)
        self._build_ui()
        self._draw_grid()

    def _build_ui(self):
        size = self.cell * 15  # 40 * 15 
        self.canvas = tk.Canvas(self.root, width=size, height=size, bg="black")
        self.canvas.pack(side=tk.LEFT)

        panel = tk.Frame(self.root, bg="white", width=200)
        panel.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        panel.pack_propagate(False) # بيثبت الحجم 

        tk.Label(panel, text="Drone Planner",
                 font=("Arial", 11, "bold"), bg="#DA0D0D", fg="white").pack(pady=8)

        tk.Button(panel, text="Next Delivery", bg="#4CAF50", fg="white",
                  font=("Arial", 10), command=self._next).pack(fill=tk.X, padx=8, pady=3)

        tk.Button(panel, text="Show All Paths", bg="#2196F3", fg="white",
                  font=("Arial", 10), command=self._show_all).pack(fill=tk.X, padx=8, pady=3)

        tk.Button(panel, text="Reset", bg="#F44336", fg="white",
                  font=("Arial", 10), command=self._reset).pack(fill=tk.X, padx=8, pady=3)

        tk.Label(panel, text="─"*22, bg="#EEEEEE").pack(pady=4)
        tk.Label(panel, text="Delivery Info:",
                 font=("Arial", 9, "bold"), bg="#EEEEEE").pack()

        self.info = tk.Text(panel, height=8, width=22, font=("Courier", 8),
                            state=tk.DISABLED, bg="white", relief=tk.FLAT)
        self.info.pack(padx=8, pady=5)

        tk.Label(panel, text="─"*22, bg="#EEEEEE").pack(pady=2)
        tk.Label(panel, text="Legend:",
                 font=("Arial", 9, "bold"), bg="#EEEEEE").pack()

        for label, color in [("Depot (D)", self.C_DEPOT), ("No-Fly (X)", self.C_NOFLY),
                              ("Delivery",  self.C_ADDR),  ("Path",       self.C_PATH),
                              ("Drone",     self.C_DRONE)]:
            row = tk.Frame(panel, bg="#EEEEEE")
            row.pack(anchor=tk.W
                     , padx=10)
            tk.Label(row, text="■", fg=color, bg="#EEEEEE",#  ■
                     font=("Arial", 11)).pack(side=tk.LEFT)
            tk.Label(row, text="    " + label, bg="#EEEEEE",
                     font=("Arial", 9)).pack(side=tk.LEFT)

    def _draw_grid(self):
        self.canvas.delete("all")
        for r in range(15):
            for c in range(15):
                x1, y1 = c*self.cell, r*self.cell
                x2, y2 = x1+self.cell, y1+self.cell
                if (r,c) == self.grid.depot:
                    color, text = self.C_DEPOT, "D"
                elif (r,c) in self.grid.no_fly_zones:
                    color, text = self.C_NOFLY, "X"
                elif (r,c) in self.grid.delivery_addresses:
                    color, text = self.C_ADDR, str(self.grid.delivery_addresses.index((r,c))+1)
                else:
                    color, text = self.C_EMPTY, ""
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
                if text:
                    self.canvas.create_text((x1+x2)//2, (y1+y2)//2,
                                            text=text, font=("Arial", 8, "bold"))

    def _draw_path(self, path):
        for r, c in path:
            if (r,c) == self.grid.depot or (r,c) in self.grid.delivery_addresses:
                continue    # يرجع ل اول الفور تاني
            x1, y1 = c*self.cell + 3, r*self.cell + 3
            self.canvas.create_rectangle(x1, y1, x1+self.cell -6, y1+self.cell -6,
                                         fill=self.C_PATH, outline="")
        if path:
            r, c = path[-1]
            cx, cy = c*self.cell+self.cell//2, r*self.cell+self.cell//2
            self.canvas.create_oval(cx-10, cy-10, cx+10, cy+10,
                                    fill=self.C_DRONE, outline="black", width=2)

    def _anim_step(self):
        if self.anim_step >= len(self.anim_path):
            return
        self.canvas.delete("drone")
        if self.anim_step > 0:  # كدا الدرون اتحركت خطوه ع الاقل 
            pr, pc = self.anim_path[self.anim_step-1]
            if (pr,pc) != self.grid.depot and (pr,pc) not in self.grid.delivery_addresses:
                x1, y1 = pc*self.cell+3, pr*self.cell+3
                self.canvas.create_rectangle(x1, y1, x1+self.cell-6, y1+self.cell-6,
                                             fill=self.C_PATH, outline="")
        r, c = self.anim_path[self.anim_step]
        cx, cy = c*self.cell+self.cell//2, r*self.cell+self.cell//2
        self.canvas.create_oval(cx-10, cy-10, cx+10, cy+10,
                                fill=self.C_DRONE, outline="black", width=2, tags="drone")
        self.anim_step += 1
        self.anim_id = self.root.after(120, self._anim_step)

    def _update_info(self, d):
        self.info.config(state=tk.NORMAL)
        self.info.delete(1.0, tk.END) # عشان يمسح القديم 
        self.info.insert(tk.END,
            f"Delivery : {d['delivery_num']}\n"
            f"Dest     : {d['destination']}\n"
            f"Length   : {d['path_length']} steps\n"
            f"Nodes    : {d['nodes_expanded']}\n"
            f"Avoided  : {d['no_fly_avoided']}\n"
            f"Status   : {d['status']}\n")
        self.info.config(state=tk.DISABLED)

    def _next(self):
        if self.anim_id:
            self.root.after_cancel(self.anim_id) # عشان مفيش اكتر من انميشن يشتغلو مع بعض 
        deliveries = self.manager.get_deliveries()
        if self.current >= len(deliveries): # len(deliveries) اللي هو ب 10 
            self.current = 0
        self._draw_grid()
        d = deliveries[self.current]
        self._update_info(d)
        self.current += 1
        self.anim_path = d["path"] # بنبعتها ل فانكشان الانيميشن 
        self.anim_step = 0
        self._anim_step()

    def _show_all(self):
        if self.anim_id:
            self.root.after_cancel(self.anim_id)
        self._draw_grid()
        for d in self.manager.get_deliveries():
            self._draw_path(d["path"])

    def _reset(self):
        if self.anim_id:
            self.root.after_cancel(self.anim_id)
        self.current = 0
        self._draw_grid()
        self.info.config(state=tk.NORMAL)    
        self.info.delete(1.0, tk.END)          
        self.info.config(state=tk.DISABLED)  

    def run(self):
        self.root.mainloop()

def project():
    print("\n" + "=" * 55)
    print("   DELIVERY DRONE PATH PLANNER - A* ALGORITHM")
    print("=" * 55)

    grid = Grid()
    grid.display_grid()

    planner =algorithm(grid)

    manager =DeliveryManager(grid, planner)
    manager.run_all_deliveries()

    reporter = StatisticsReporter(manager)
    reporter.print_all_path_coordinates()
    reporter.print_summary_table()

    
    gui = GUI(grid, manager)
    gui.run()


if __name__ == "__main__":
    project()