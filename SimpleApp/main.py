import tkinter as tk
from tkinter import messagebox
from collections import defaultdict
from datetime import datetime, date, timedelta
from tkcalendar import Calendar
# I started working with ammount of shifts, but I'm going to change to ammount of hours because I think it's the  best design
# option

TOTAL_DAYS = 30

SHIFTS_PER_DAY = [8, 8, 8]   # change freely (e.g. [6, 6, 12])

class ShiftCalendar:
    def __init__(self, days):
        self.days=days
        
class Day:
    def __init__(self, id, date:date, shifts=[8,8,8]):
        self.id = id
        self.date = date
        if sum(shifts)==24:
            self.shifts = shifts
        else: 
            raise Exception('The hours of the shift do not sum 24 hours')
        
class Doctor:
    def __init__(self, name, preset_hours=0, limit_hours=40, record=[]):
        self.name = name
        self.unavailable = set() # Days the doctor is going to be unavailable
        self.preset_hours = preset_hours # Days the doctor has already worked
        self.limit_hours = limit_hours
        self.record = record

def distribute_hours(doctors, days):
    assignments = defaultdict(list)

    for day_obj in days:
        for shift_hours in day_obj.shifts:
            eligible = [
                d for d in doctors
                if day_obj.id not in d.unavailable
            ]

            if not eligible:
                assignments[day_obj.id].append(
                    f"{shift_hours}h → NO AVAILABLE DOCTOR"
                )
                continue

            eligible.sort(key=lambda d: d.preset_hours)
            chosen = eligible[0]

            chosen.preset_hours += shift_hours
            assignments[day_obj.id].append(
                f"{shift_hours}h → {chosen.name}"
            )

    return assignments


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Shift Distributor")

        self.doctors = []
        self.days = []  # List of Day objects

        # Doctor input
        # Name
        tk.Label(root, text="Doctor name").grid(row=0, column=0)
        self.name_entry = tk.Entry(root)
        self.name_entry.grid(row=0, column=1)
        # Presets days
        tk.Label(root, text="Preset hours worked").grid(row=1, column=0)
        self.preset_entry = tk.Entry(root)
        self.preset_entry.grid(row=1, column=1)
        # Unavailable days
        tk.Label(root, text="Unavailable days (comma-separated)").grid(row=2, column=0)
        self.days_entry = tk.Entry(root)
        self.days_entry.grid(row=2, column=1)
        
        # Calendar range selection
        try:
            
            self.has_calendar = True
        except ImportError:
            self.has_calendar = False
        tk.Label(root, text="Select start date").grid(row=5, column=0)
        self.start_cal = tk.Entry(root)
        self.start_cal.grid(row=5, column=1)
        tk.Label(root, text="Select end date").grid(row=6, column=0)
        self.end_cal = tk.Entry(root)
        self.end_cal.grid(row=6, column=1)
        tk.Button(root, text="Set planning range", command=self.set_days_range).grid(row=6, column=2)

        # Action Buttons
        # Set Unavailable Days
        tk.Button(root, text="Set unavailable", command=self.set_unavailable)\
            .grid(row=7, column=2)
        # CRUD Doctor buttons
        tk.Button(root, text="Add doctor", command=self.add_doctor)\
            .grid(row=0, column=2)
        tk.Button(root, text="Update doctor", command=self.update_doctor)\
            .grid(row=1, column=2)
        tk.Button(root, text="Delete doctor", command=self.delete_doctor)\
            .grid(row=2, column=2)
        # Generate
        tk.Button(root, text="Generate shifts", command=self.generate)\
            .grid(row=8, column=0, columnspan=3, pady=10)

        # Doctor list
        self.listbox = tk.Listbox(root, width=45)
        self.listbox.grid(row=9, column=0, columnspan=3)
        self.listbox.bind("<<ListboxSelect>>", self.load_selected)

        # Remove demo days, use calendar selection
    def set_days_range(self):
        """
        Create Day objects for the selected date range.
        """
        try:
            start_str = self.start_cal.get().strip()
            end_str = self.end_cal.get().strip()
            start_date = datetime.strptime(start_str, "%d/%m/%Y").date()
            end_date = datetime.strptime(end_str, "%d/%m/%Y").date()
            if end_date < start_date:
                messagebox.showerror("Error", "End date must be after start date")
                return
            self.days = []
            day_count = (end_date - start_date).days + 1
            for i in range(day_count):
                d = Day(id=i+1, date=start_date + timedelta(days=i), shifts=[8,8,8])
                self.days.append(d)
            messagebox.showinfo("Days planned", f"Planned {day_count} days from {start_date.strftime('%d-%m-%Y')} to {end_date.strftime('%d-%m-%Y')}")
        except Exception as e:
            messagebox.showerror("Error", f"Invalid date format. Use DD-MM-YYYY. {e}")

        
    def add_doctor(self):
        name = self.name_entry.get().strip()
        if not name:
            return
        
        try:
            preset = int(self.preset_entry.get() or 0)
        except ValueError:
            messagebox.showerror("Error", "Hours must must be a number")
            return

        doctor = Doctor(name, preset)
        doctor.unavailable = self.parse_days()
        
        self.doctors.append(doctor)
        self.refresh_list()
        self.clear_inputs()
        
    def update_doctor(self):
        idx = self.get_selected_index()
        if idx is None:
            return


        try:
            doctor = self.doctors[idx]  
            doctor.name = self.name_entry.get().strip()
            doctor.assigned = int(self.preset_entry.get() or 0)
            doctor.unavailable = self.parse_days()
        except ValueError:
            messagebox.showerror("Error", "Invalid input")
            return

        self.refresh_list()
        
    def delete_doctor(self):
        idx = self.get_selected_index()
        if idx is None:
            return

        del self.doctors[idx]
        self.refresh_list()
        self.clear_inputs() 

    def set_unavailable(self):
        if not self.listbox.curselection():
            return

        idx = self.listbox.curselection()[0]
        doctor = self.doctors[idx]

        try:
            days = {
                int(d.strip())
                for d in self.days_entry.get().split(",")
                if d.strip()
            }
        except ValueError:
            messagebox.showerror("Error", "Invalid days format")
            return

        doctor.unavailable = days
        self.days_entry.delete(0, tk.END)
        
    def set_days(self):
        self.total_days.get()
    
    def generate(self):
        # Assign shifts using Day objects
        try:
            result = distribute_hours(self.doctors, self.days)
        except Exception as e:
            messagebox.showerror('Error', str(e))
            return

        output = []
        for day_id, shifts in result.items():
            # Find the Day object for this id
            day_obj = next((d for d in self.days if d.id == day_id), None)
            if day_obj:
                output.append(f"Day {day_obj.id} ({day_obj.date.strftime('%d-%m-%Y')}):")
                for s in shifts:
                    output.append(f"  {s}")
                output.append("")
        messagebox.showinfo("Schedule", "\n".join(output))

    def create_days_demo(self):
        # For demonstration, create 5 days with different dates and shift hours
        base_date = date.today()
        self.days = [
            Day(id=i+1, date=base_date + timedelta(days=i), shifts=[8,8,8]) if i % 2 == 0 else
            Day(id=i+1, date=base_date + timedelta(days=i), shifts=[6,6,12])
            for i in range(5)
        ]

    # --- Helpers ---

    def parse_days(self):
        if not self.days_entry.get().strip():
            return set()

        try:
            return {
                int(d.strip())
                for d in self.days_entry.get().split(",")
                if d.strip()
            }
        except ValueError:
            raise ValueError

    def get_selected_index(self):
        if not self.listbox.curselection():
            return None
        return self.listbox.curselection()[0]

    def load_selected(self, _):
        idx = self.get_selected_index()
        if idx is None:
            return

        d = self.doctors[idx]
        
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, d.name)

        self.preset_entry.delete(0, tk.END)
        self.preset_entry.insert(0, str(d.preset_hours))

        self.days_entry.delete(0, tk.END)
        self.days_entry.insert(
            0,
            ",".join(str(day) for day in sorted(d.unavailable))
        )

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        for d in self.doctors:
            self.listbox.insert(
                tk.END,
                f"{d.name} | preset={d.preset_hours} | unavailable={sorted(d.unavailable)}"
            )

    def clear_inputs(self):
        self.name_entry.delete(0, tk.END)
        self.preset_entry.delete(0, tk.END)
        self.days_entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()

# TEST CASES

# Basic