import sqlite3
from cli import Student, StudentUpdate, StudentManager, StudentRepository
import tkinter as tk
from tkinter import ttk, messagebox

class Application:
    def __init__(self, root):
        self.conn = sqlite3.connect("student.db")
        repository = StudentRepository(self.conn)
        self.manager = StudentManager(repository)
        repository.create_table()
        self.root = root
        root.title("Main")
        root.geometry("1200x480")

        self.selected_id = None
        self.get_list = tk.Button(root, text="Hiển thị danh sách", command=self.on_get_list)
        self.get_list.place(x=10, y=160, width=180, height=40)
        tk.Button(root, text="Thêm", command=self.on_add).place(x=630, y=75, width=96, height=32)
        tk.Button(root, text="Cập nhật", command=self.on_update).place(x=730, y=75, width=96, height=32)
        tk.Button(root, text="Xóa", command=self.on_delete).place(x=830, y=75, width=96, height=32)

        self.tree_frame = ttk.Frame(root)
        self.tree_frame.place(x=10, y=220, width=1180, height=250)

        vertical_scroll = ttk.Scrollbar(
            self.tree_frame,
            orient="vertical",
        )
        horizontal_scroll = ttk.Scrollbar(
            self.tree_frame,
            orient="horizontal",
        )

        self.treeview1 = ttk.Treeview(
            self.tree_frame,
            columns=(
                "col1",
                "col2",
                "col3",
                "col4",
                "col5",
                "col6",
                "col7",
                "col8",
            ),
            show="headings",
            selectmode="browse",
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set,
        )

        vertical_scroll.config(command=self.treeview1.yview)
        horizontal_scroll.config(command=self.treeview1.xview)

        self.treeview1.heading("col1", text="ID")
        self.treeview1.heading("col2", text="Tên")
        self.treeview1.heading("col3", text="Tuổi")
        self.treeview1.heading("col4", text="Điểm Toán")
        self.treeview1.heading("col5", text="Điểm Văn")
        self.treeview1.heading("col6", text="Điểm Anh")
        self.treeview1.heading("col7", text="Điểm TB")
        self.treeview1.heading("col8", text="Xếp loại")

        columns = (
            ("col1", "ID", 60),
            ("col2", "Tên", 220),
            ("col3", "Tuổi", 70),
            ("col4", "Điểm Toán", 130),
            ("col5", "Điểm Văn", 130),
            ("col6", "Điểm Anh", 130),
            ("col7", "Điểm TB", 130),
            ("col8", "Xếp loại", 140),
        )

        for column, text, width in columns:
            self.treeview1.heading(column, text=text)
            self.treeview1.column(
                column,
                width=width,
                minwidth=width,
                anchor="center",
            )

        self.treeview1.column("col2", anchor="w")

        self.treeview1.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew",
        )
        self.treeview1.bind("<<TreeviewSelect>>", self.on_treeview_select)

        self.tree_frame.grid_rowconfigure(0, weight=1)
        self.tree_frame.grid_columnconfigure(0, weight=1)

        self.label1 = tk.Label(root, text="Tên")
        self.label1.place(x=20, y=0, width=30, height=30)
        self.name = tk.Text(root)
        self.name.place(x=16, y=30, width=220, height=30)

        self.label2 = tk.Label(root, text="Tuổi")
        self.label2.place(x=260, y=0, width=35, height=30)
        self.age = tk.Text(root)
        self.age.place(x=260, y=30, width=50, height=30)

        self.label3 = tk.Label(root, text="Điểm Toán")
        self.label3.place(x=360, y=0, width=90, height=30)
        self.math = tk.Text(root)
        self.math.place(x=360, y=30, width=90, height=30)

        self.label4 = tk.Label(root, text="Điểm Văn")
        self.label4.place(x=500, y=0, width=90, height=30)
        self.literature = tk.Text(root)
        self.literature.place(x=500, y=30, width=90, height=30)

        self.label5 = tk.Label(root, text="Điểm Anh")
        self.label5.place(x=630, y=0, width=90, height=30)
        self.english = tk.Text(root)
        self.english.place(x=630, y=30, width=100, height=30)


        self.label6 = tk.Label(root, text="Tên")
        self.label6.place(x=16, y=92, width=30, height=30)
        self.name_search = tk.Text(root)
        self.name_search.place(x=16, y=120, width=220, height=30)

        self.button3 = tk.Button(root, text="Tìm", command=self.on_search)
        self.button3.place(x=240, y=120, width=96, height=32)

    def on_get_list(self):
        students = self.manager.get_all()
        self.load_treeview1(students)
    def on_add(self):
        try:
            name = self.name.get("1.0", "end-1c") 
            age = int(self.age.get("1.0", "end-1c"))
            math = float(self.math.get("1.0", "end-1c"))
            literature = float(self.literature.get("1.0", "end-1c"))
            english = float(self.english.get("1.0", "end-1c"))

            if not name:
                raise ValueError("name is required")
            for score in (math, literature, english):
                if score < 0 or score > 10:
                    raise ValueError("score is invalid")
            student = Student(name, age, math, literature, english)

            self.manager.create_student([student])
            self.on_get_list()
            for text in (self.name, self.age, self.math, self.literature, self.english):
                text.delete("1.0", "end")
        except ValueError as err:
            messagebox.showerror("Dữ liệu không hợp lệ", str(err))
    
    def on_search(self):
        try:
            query = self.name_search.get("1.0", "end-1c")
            students = self.manager.search(query)
            self.load_treeview1(students)
        except ValueError as err:
            messagebox.showerror("Error", str(err))
    
    def load_treeview1(self, students: list[Student]):
        self.treeview1.delete(*self.treeview1.get_children())
        for student in students:
            avg = self.manager.calculator_avg(student)
            classification = self.manager.classification(student)

            self.treeview1.insert("", "end", values=(
                student.id,
                student.name,
                student.age,
                student.score_math,
                student.score_literature,
                student.score_english,
                avg,
                classification,
            ))

    def on_treeview_select(self, _):
        selected = self.treeview1.selection()
        if not selected:
            return
        value = self.treeview1.item(selected[0], "values")
        (id, name, age, math, literature, english, _, _) = value

        self.selected_id = id
        self.name.delete("1.0", "end")
        self.name.insert("1.0", name)
        self.age.delete("1.0", "end")
        self.age.insert("1.0", age)
        self.math.delete("1.0", "end")
        self.math.insert("1.0", math)
        self.literature.delete("1.0", "end")
        self.literature.insert("1.0", literature)
        self.english.delete("1.0", "end")
        self.english.insert("1.0", english)

    def on_update(self):
        if self.selected_id is None:
            messagebox.showerror("Error", "message error!")
            return
    
        name = self.name.get("1.0", "end-1c") 
        age = int(self.age.get("1.0", "end-1c"))
        math = float(self.math.get("1.0", "end-1c"))
        literature = float(self.literature.get("1.0", "end-1c"))
        english = float(self.english.get("1.0", "end-1c"))
        if not name:
            raise ValueError("name is required")
        for score in (math, literature, english):
            if score < 0 or score > 10:
                raise ValueError("score is invalid")
        
        student = StudentUpdate(name, age, math, literature, english)
        self.manager.update(self.selected_id, student)
        self.on_get_list()

    def on_delete(self):
        if self.selected_id is None:
            messagebox.showerror("Error", "message error!")
            return
        self.manager.delete(self.selected_id)
        for text in (self.name, self.age, self.math, self.literature, self.english):
            text.delete("1.0", "end")
        self.on_get_list()
            
if __name__ == "__main__":
    root = tk.Tk()
    app = Application(root)
    root.mainloop()
