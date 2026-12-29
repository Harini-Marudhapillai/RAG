context = """
Students must maintain 80% attendance
to become eligible for examinations.
"""

question = "What is the attendance requirement?"

answer_1 = """
Students must maintain 80% attendance.
"""

answer_2 = """
Students must maintain 90% attendance.
"""

print("CONTEXT:")
print(context)

print("\nQUESTION:")
print(question)

print("\nANSWER 1:")
print(answer_1)

print("\nANSWER 2:")
print(answer_2)

# Simple evaluation
if "80%" in answer_1 and "80%" in context:
    print("\nAnswer 1: Faithful")

if "90%" in answer_2 and "90%" not in context:
    print("Answer 2: Not Faithful")