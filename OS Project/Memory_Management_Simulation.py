import tkinter as tk
from tkinter import messagebox

MEMORY_SIZE = 400

class MemoryBlock:
    def __init__(self, start, size, process=None):
        self.start = start
        self.size = size
        self.process = process
        self.just_allocated = False

class MemoryManager:
    def __init__(self):
        self.blocks = [
            MemoryBlock(0, 50),                   # Free
            MemoryBlock(50, 30, "P1"),            # Occupied
            MemoryBlock(80, 70),                  # Free
            MemoryBlock(150, 100, "P2"),          # Occupied
            MemoryBlock(250, 40),                 # Free
            MemoryBlock(290, 60, "P3"),           # Occupied
            MemoryBlock(350, 50),                 # Free
        ]
        self.last_alloc_index = 0
        self.last_log = ""
        


    def allocate_next_fit(self, process_id, size):
        self.clear_allocation_flags()
        start_index = self.last_alloc_index
        for i in range(len(self.blocks)):
            index = (start_index + i) % len(self.blocks)
            block = self.blocks[index]
            if block.process is None and block.size >= size:
                self.split_block(index, process_id, size)
                self.last_alloc_index = index
                self.blocks[index].just_allocated = True
                self.last_log = f"Next Fit: Allocated {process_id} ({size} KB)"
                return True
        self.last_log = f"Next Fit: Failed to allocate {process_id} ({size} KB)"
        return False

    def allocate_worst_fit(self, process_id, size):
        self.clear_allocation_flags()
        max_index = -1
        max_size = -1
        for i, block in enumerate(self.blocks):
            if block.process is None and block.size >= size and block.size > max_size:
                max_index = i
                max_size = block.size
        if max_index != -1:
            self.split_block(max_index, process_id, size)
            self.blocks[max_index].just_allocated = True
            self.last_log = f"Worst Fit: Allocated {process_id} ({size} KB)"
            return True
        self.last_log = f"Worst Fit: Failed to allocate {process_id} ({size} KB)"
        return False

    def split_block(self, index, process_id, size):
        block = self.blocks[index]
        if block.size > size:
            new_block = MemoryBlock(block.start + size, block.size - size)
            self.blocks.insert(index + 1, new_block)
        self.blocks[index] = MemoryBlock(block.start, size, process_id)

    def deallocate(self, process_id):
        self.clear_allocation_flags()
        found = False
        for block in self.blocks:
            if block.process == process_id:
                block.process = None
                found = True
        if found:
            self.merge_free_blocks()
            self.last_log = f"Deallocated {process_id}"
        else:
            self.last_log = f"Process {process_id} not found"

    def merge_free_blocks(self):
        i = 0
        while i < len(self.blocks) - 1:
            current = self.blocks[i]
            nxt = self.blocks[i + 1]
            if current.process is None and nxt.process is None:
                current.size += nxt.size
                self.blocks.pop(i + 1)
            else:
                i += 1

    def clear_allocation_flags(self):
        for block in self.blocks:
            block.just_allocated = False

class MemorySimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Allocation Simulator")
        self.manager = MemoryManager()
        self.selected_algorithm = tk.StringVar(value="Next Fit")

        self.build_ui()

    def build_ui(self):
        # Control panel
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=10)

        tk.Label(control_frame, text="Algorithm:").grid(row=0, column=0)
        tk.OptionMenu(control_frame, self.selected_algorithm, "Next Fit", "Worst Fit").grid(row=0, column=1)

        tk.Label(control_frame, text="Process Name:").grid(row=1, column=0)
        self.process_entry = tk.Entry(control_frame)
        self.process_entry.grid(row=1, column=1)

        tk.Label(control_frame, text="Size (KB):").grid(row=2, column=0)
        self.size_entry = tk.Entry(control_frame)
        self.size_entry.grid(row=2, column=1)

        tk.Button(control_frame, text="Allocate", command=self.allocate_memory).grid(row=3, column=0, pady=5)
        tk.Button(control_frame, text="Deallocate", command=self.deallocate_memory).grid(row=3, column=1)
        tk.Button(control_frame, text="Reset", command=self.reset_simulation).grid(row=4, column=0, columnspan=2, pady=5)

        # Canvas for memory visualization
        self.canvas = tk.Canvas(self.root, width=500, height=MEMORY_SIZE + 60, bg="white")
        self.canvas.pack(pady=10)

        # Log display
        self.log_label = tk.Label(self.root, text="", fg="blue", font=("Arial", 10))
        self.log_label.pack()

        self.draw_memory()

    def allocate_memory(self):
        pid = self.process_entry.get().strip()
        try:
            size = int(self.size_entry.get())
            if not pid or size <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid process name and size (KB > 0).")
            return

        success = False
        if self.selected_algorithm.get() == "Next Fit":
            success = self.manager.allocate_next_fit(pid, size)
        elif self.selected_algorithm.get() == "Worst Fit":
            success = self.manager.allocate_worst_fit(pid, size)

        if not success:
            messagebox.showwarning("Allocation Failed", self.manager.last_log)

        self.draw_memory()

    def deallocate_memory(self):
        pid = self.process_entry.get().strip()
        if not pid:
            messagebox.showerror("Missing Input", "Enter the process name to deallocate.")
            return
        self.manager.deallocate(pid)
        self.draw_memory()

    def reset_simulation(self):
        self.manager.reset()
        self.process_entry.delete(0, tk.END)
        self.size_entry.delete(0, tk.END)
        self.draw_memory()

    def draw_memory(self):
        self.canvas.delete("all")
        y = 10
        for i, block in enumerate(self.manager.blocks):
            color = "orange" if block.just_allocated else "lightgreen" if block.process else "lightgrey"
            self.canvas.create_rectangle(50, y, 450, y + block.size, fill=color, outline="black", width=2)
            self.canvas.create_text(30, y + block.size / 2, text=f"#{i}", font=("Arial", 10, "bold"))
            label = block.process if block.process else "Free"
            self.canvas.create_text(250, y + block.size / 2, text=label, font=("Arial", 10))
            self.canvas.create_text(470, y + block.size / 2, text=f"{block.size} KB", fill="blue", font=("Arial", 8))
            y += block.size
        self.log_label.config(text=self.manager.last_log)

if __name__ == "__main__":
    root = tk.Tk()
    app = MemorySimulatorApp(root)
    root.mainloop()
