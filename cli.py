import sqlite3
from typing import Optional

class Student():
    def __init__(self, name: str, age: int, score_math: float = 0.0, score_literature: float = 0.0,
                    score_english: float = 0.0, id: int = Optional):
        self.name               = name
        self.age                = age
        self.score_math         = score_math
        self.score_literature   = score_literature
        self.score_english      = score_english
        self.id = id

class StudentUpdate():
    def __init__(self, name: str, age: int, score_math: float, score_literature: float,
                score_english: float):
        self.name               = name
        self.age                = age
        self.score_math         = score_math
        self.score_literature   = score_literature
        self.score_english      = score_english

class StudentManager:
    def __init__(self, student_repository: StudentRepository):
        #self.students: list[Student] = []
        self.student_repository = student_repository

    #Hiển thị danh sách tổng hợp
    def info_student(self, student: Student) -> str:
        return(
            "----------------\n"
            f"Id: {student.id}\n"
            f"Tên: {student.name} - Tuổi: {student.age}\n"
            f"Điểm Toán: {student.score_math} - Điểm Văn: {student.score_literature} - Điểm Anh: {student.score_english}\n" 
            f"ĐTB: {self.calculator_avg(student)} - XL: {self.classification(student)}\n"
            "----------------"
        )

    #Nhập danh sách học sinh
    def create_student(self, list_student: list[Student]):
        self.student_repository.insert(list_student)

    #Tính điểm trung bình
    @staticmethod
    def calculator_avg(student: Student) -> float:
        return round((student.score_math + student.score_literature + student.score_english) / 3, 2)

    # Xếp loại học lực bằng điều kiện
    # DTB ≥ 8.0: Giỏi
    # 6.5–7.9: Khá
    # 5.0–6.4: Trung bình
    # < 5.0: Yếu
    def classification(self, student: Student) -> str: 
        if self.calculator_avg(student) >= 8.0:
           return "Giỏi"
        elif self.calculator_avg(student) >= 6.5 and self.calculator_avg(student) <= 7.9:
           return "Khá"
        elif self.calculator_avg(student) >= 5.0 and self.calculator_avg(student) <= 6.4:
           return "Trung bình"
        else:
           return "Yếu"

    def get_all(self) -> list[Student]:
        return self.student_repository.find_all()
    
    def find_student(self, id: int) -> Student | None:
        return self.student_repository.find_student_by_id(id)
    
    def search(self, name: str) -> list[Student] | None:
        students = self.student_repository.find_by_name(name)
        if len(students) > 0:
            return students
        return None

    def update(self, id: int, params: StudentUpdate) -> bool:
        return self.student_repository.update(id, params)
    
    def delete(self, id: int) -> int:
        return self.student_repository.delete(id)
        #self.students.remove(student)

    @staticmethod
    def enter_score(message: str) -> float:
        while True:
            val = float(input(f"{message}"))
            if val < 0 or val > 10:
                print("Điểm không hợp lệ!")
                continue
            return val

class StudentRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self.conn.row_factory = sqlite3.Row
        

    def create_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER,
                    score_math FLOAT,
                    score_literature FLOAT,
                    score_english FLOAT
                )""")
        
    def insert(self, students: list[Student]) -> int:
        data = [(s.name, s.age, s.score_math, s.score_literature, s.score_english) for s in students]

        with self.conn:
            query = self.conn.executemany("""
                INSERT INTO students (name, age, score_math, score_literature, score_english) 
                VALUES (?, ?, ?, ?, ?)
                """, data)
        return query.rowcount

    def find_student_by_id(self, id: int) -> Student | None:
        student = self.conn.execute("""
                SELECT * FROM students WHERE id = ?
            """, (id,)).fetchone()
        
        if student is None:
            return None
        return Student(**student)

    def find_all(self) -> list[Student]:
        students = self.conn.execute("""
            SELECT * FROM students
        """).fetchall()
        
        return [Student(**s) for s in students]

    def find_by_name(self, name: str) -> list[Student]:
        students = self.conn.execute("""
            SELECT * FROM students WHERE name LIKE ?
        """, (f"%{name}%",)).fetchall()

        return [Student(**s) for s in students]

    def update(self, id: int, student: StudentUpdate) -> bool:
        with self.conn:
            query = self.conn.execute("""
            UPDATE students SET name = ?, age = ?, score_math = ?, score_literature = ?, score_english = ?
            WHERE id = ?
            """, (student.name, student.age, student.score_math, student.score_literature, student.score_english, id))

        return query.rowcount > 0

    def delete(self, id: int) -> int:
        with self.conn:
            query = self.conn.execute("""
                DELETE FROM students WHERE id = ?
            """, (id,))
        return query.rowcount
    
def main() -> None:
    conn = sqlite3.connect("student.db")
    try:

        student_repository  = StudentRepository(conn)
        manager             = StudentManager(student_repository)
        manager.student_repository.create_table()
    
        while True:
            print("1.Thêm học sinh")
            print("2.Hiển thị danh sách học sinh")
            print("3.Tìm học sinh theo tên")
            print("4.Cập nhật học sinh")
            print("5.Xóa học sinh")
            print("6.Thoát")

            chose = int(input("Chọn chức năng: "))
            match chose:
                case 1:
                    students: list[Student] = []
                    quantity = int(input(
                        "----------------\n"
                        "Nhập số lượng học sinh: "
                    ))
                    for i in range(quantity):
                        print("=======================")
                        print(f"Nhập học sinh thứ {i + 1}")
                        name                = input("Nhập tên học sinh: ")
                        age                 = input("Nhập tuổi học sinh: ")
                        score_math          = manager.enter_score("Nhập điểm Toán: ")
                        score_literature    = manager.enter_score("Nhập điểm Văn: ")
                        score_english       = manager.enter_score("Nhập điểm Anh: ")

                        student = Student(name, age, score_math, score_literature, score_english)
                        students.append(student)

                    manager.create_student(students)
                    print("----------------")
                case 2:
                    for student in manager.get_all():
                        print(manager.info_student(student))
                case 3:
                    name = input(
                        "----------------\n"
                        "Nhập tên học sinh cần tìm: "
                    )
                    students = manager.search(name)
                    if students is None:
                        print(
                            "----------------\n"
                            f"Không tìm thấy học sinh {name}!\n"
                            "----------------"
                        )
                        continue
                    for student in students:
                        print(manager.info_student(student))
                    
                case 4:
                    id  = input("Nhập id học sinh cần cập nhật: ")
                    exists = manager.find_student(id)
                    if exists is None:
                        print(
                            "Học sinh không tồn tại!\n"
                            "----------------"
                        )
                        continue

                    nameUpdate          = input("Nhập tên học sinh: ")
                    age                 = input("Nhập tuổi học sinh: ")
                    score_math          = manager.enter_score("Nhập điểm Toán: ")
                    score_literature    = manager.enter_score("Nhập điểm Văn: ")
                    score_english       = manager.enter_score("Nhập điểm Anh: ")

                    student = StudentUpdate(nameUpdate, age, score_math, score_literature, score_english)
                    
                    result = manager.update(id, student)
                    if result is False:
                        print(
                            "Cập nhật thất bại!\n"
                            "----------------"
                        )
                case 5:
                    id = input("Nhập id học sinh: ")
                    stu = manager.find_student(id)
                    if stu is None:
                        print(
                            "Học sinh không tồn tại!\n"
                            "----------------"
                        )
                        continue

                    manager.delete(id)
                case 6:
                    break
                case _:
                    print(
                        "----------------\n"
                        "Chức năng không hợp lệ!\n"
                        "----------------\n"
                    )
    except ValueError as err:
        print(f"Error: {err}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()