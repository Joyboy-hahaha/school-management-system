
def merge_sort_students(students):
    if len(students) <= 1:
        return students

    middle = len(students) // 2

    left = merge_sort_students(students[:middle])
    right = merge_sort_students(students[middle:])

    return merge(left, right)


def merge(left, right):
    result = []

    i = 0
    j = 0

    while i < len(left) and j < len(right):

        left_name = (
            left[i].first_name + " " + left[i].last_name
        ).lower()

        right_name = (
            right[j].first_name + " " + right[j].last_name
        ).lower()

        if left_name <= right_name:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result


def insertion_sort_students(students):
    students = students[:]

    for i in range(1, len(students)):

        current_student = students[i]
        j = i - 1

        while (
            j >= 0
            and students[j].roll_number > current_student.roll_number
        ):
            students[j + 1] = students[j]
            j -= 1

        students[j + 1] = current_student

    return students


def linear_search_students(students, query):
    query = query.strip().casefold()
    results = []

    if not query:
        return results

    for student in students:
        searchable_fields = [
            student.first_name,
            student.last_name,
            f"{student.first_name} {student.last_name}",
            student.admission_number,
            student.guardian_name,
            str(student.roll_number),
        ]

        if any(query in str(value).casefold() for value in searchable_fields):
            results.append(student)

    return results
