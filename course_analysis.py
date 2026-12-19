from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP


DEFAULT_LETTER_SCALE = {
    "AA": 90,
    "BA": 85,
    "BB": 80,
    "CB": 75,
    "CC": 70,
    "DC": 65,
    "DD": 60,
    "FD": 50,
    "FF": 0
}


def read_number(value, name, optional=False):
    if value is None or value == "":
        if optional:
            return None
        raise ValueError(f"{name} boş bırakılamaz.")

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{name} geçerli bir sayı olmalıdır.")

    if not number.is_finite() or not 0 <= number <= 100:
        raise ValueError(f"{name} 0 ile 100 arasında olmalıdır.")

    if number != number.quantize(Decimal("0.01")):
        raise ValueError(f"{name} en fazla iki ondalık basamak içermelidir.")

    return number


def read_absence(value, name):
    if value is None or value == "":
        return None

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{name} geçerli bir tam sayı olmalıdır.")

    if (
        not number.is_finite()
        or number < 0
        or number > 2147483647
        or number != number.to_integral_value()
    ):
        raise ValueError(f"{name} geçerli bir pozitif tam sayı veya sıfır olmalıdır.")

    return int(number)


def validate_letter_scale(scale):
    if not isinstance(scale, dict):
        raise ValueError("Harf notu aralıkları geçersiz.")

    if set(scale) != set(DEFAULT_LETTER_SCALE):
        raise ValueError("Bütün harf notu sınırları girilmelidir.")

    values = {}

    for letter in DEFAULT_LETTER_SCALE:
        values[letter] = read_number(scale[letter], letter)

    limits = list(values.values())

    if limits[-1] != 0:
        raise ValueError("FF alt sınırı 0 olmalıdır.")

    if any(a <= b for a, b in zip(limits, limits[1:])):
        raise ValueError("Harf notu sınırları azalan sırada olmalıdır.")

    return values


def calculate_letter_grade(average, scale):
    for letter, minimum in scale.items():
        if average >= minimum:
            return letter

    return "FF"


def calculate_course_analysis(data):
    if not isinstance(data, dict):
        raise ValueError("Geçersiz veri.")

    course_name = data.get("course_name", "")

    if not isinstance(course_name, str):
        raise ValueError("Ders adı geçersiz.")

    course_name = course_name.strip()

    if not course_name or len(course_name) > 150:
        raise ValueError("Ders adı 1-150 karakter olmalıdır.")

    midterm = read_number(data.get("midterm_grade"), "Vize notu")
    final = read_number(data.get("final_grade"), "Final notu", True)

    midterm_weight = read_number(
        data.get("midterm_weight"), "Vize ağırlığı"
    )

    final_weight = read_number(
        data.get("final_weight"), "Final ağırlığı"
    )

    if midterm_weight <= 0 or final_weight <= 0:
        raise ValueError("Vize ve final ağırlıkları sıfırdan büyük olmalıdır.")

    passing_grade = read_number(
        data.get("passing_grade"), "Geçme notu"
    )

    minimum_final = read_number(
        data.get("minimum_final_grade"), "Minimum final notu", True
    )

    absences = read_absence(
        data.get("absences"), "Devamsızlık sayısı"
    )

    maximum_absences = read_absence(
        data.get("maximum_absences"), "Devamsızlık sınırı"
    )

    if (absences is None) != (maximum_absences is None):
        raise ValueError("Devamsızlık bilgileri birlikte girilmelidir.")

    scale = validate_letter_scale(
        data.get("letter_grade_scale", DEFAULT_LETTER_SCALE)
    )

    total_weight = midterm_weight + final_weight
    current_total = midterm * midterm_weight / 100

    optional_grades = {}

    for field in ["quiz", "project", "lab"]:
        grade = read_number(
            data.get(f"{field}_grade"), f"{field} notu", True
        )

        weight = read_number(
            data.get(f"{field}_weight", 0), f"{field} ağırlığı"
        )

        if grade is None and weight > 0:
            raise ValueError(f"{field} notu girilmelidir.")

        if grade is not None and weight <= 0:
            raise ValueError(f"{field} ağırlığı sıfırdan büyük olmalıdır.")

        total_weight += weight

        if grade is not None:
            current_total += grade * weight / 100

        optional_grades[f"{field}_grade"] = grade
        optional_grades[f"{field}_weight"] = weight

    if total_weight != 100:
        raise ValueError("Not ağırlıklarının toplamı %100 olmalıdır.")

    attendance_ok = (
        maximum_absences is None
        or absences <= maximum_absences
    )

    average = None
    letter_grade = None
    required_final = None
    possible_letters = []

    if final is None:
        required_final = (
            (passing_grade - current_total) * 100 / final_weight
        )

        required_final = max(
            Decimal("0"),
            required_final,
            minimum_final or Decimal("0")
        )

        required_final = required_final.quantize(
            Decimal("0.01"), rounding=ROUND_CEILING
        )

        lowest_average = current_total
        highest_average = current_total + final_weight

        lowest_letter = calculate_letter_grade(lowest_average, scale)
        highest_letter = calculate_letter_grade(highest_average, scale)

        letters = list(scale.keys())

        possible_letters = letters[
            letters.index(highest_letter):
            letters.index(lowest_letter) + 1
        ]

        if not attendance_ok:
            result = "Devamsizliktan kaldi"
        elif required_final > 100:
            result = "Gecmek mumkun degil"
        else:
            result = "Final bekleniyor"

    else:
        raw_average = current_total + final * final_weight / 100

        average = raw_average.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        letter_grade = calculate_letter_grade(raw_average, scale)

        final_ok = minimum_final is None or final >= minimum_final

        if not attendance_ok:
            result = "Devamsizliktan kaldi"
        elif not final_ok:
            result = "Final sinirindan kaldi"
        elif raw_average >= passing_grade:
            result = "Basarili"
        else:
            result = "Basarisiz"

    response = {
        "course_name": course_name,
        "midterm_grade": midterm,
        "final_grade": final,
        "midterm_weight": midterm_weight,
        "final_weight": final_weight,
        "passing_grade": passing_grade,
        "minimum_final_grade": minimum_final,
        "absences": absences,
        "maximum_absences": maximum_absences,
        "letter_grade_scale": {
            letter: float(value)
            for letter, value in scale.items()
        },
        "average_grade": average,
        "required_final_grade": required_final,
        "letter_grade": letter_grade,
        "possible_letters": possible_letters,
        "attendance_ok": attendance_ok,
        "result": result
    }

    response.update(optional_grades)

    return {
        key: float(value) if isinstance(value, Decimal) else value
        for key, value in response.items()
    }