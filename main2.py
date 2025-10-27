person = {"name": "山田太郎", 
"age": 30, "prefecture": "東京都"}
person["job"] = "エンジニア"
for key, value in person.items():
        print(f"{key}: {value}")

# 辞書の各値を要素に持つリストを作成
person_values = list(person.values())
print("\n辞書の値から作成したリスト:")
print(person_values)

# リストの各要素を表示
print("\nリストの各要素:")
for i, value in enumerate(person_values):
    print(f"インデックス {i}: {value}")
    def calculate_triangle_area(base, height):
        """
        Calculate the area of a triangle given its base and height.

        Args:
            base (float): Length of the triangle's base. Must be a non-negative number.
            height (float): Height corresponding to the base. Must be a non-negative number.

        Returns:
            float: The area of the triangle, computed as (base * height) / 2.

        Raises:
            TypeError: If base or height is not a numeric type.
            ValueError: If base or height is negative.

        Examples:
            >>> calculate_triangle_area(10, 5)
            25.0
        """

    return base * height / 2
