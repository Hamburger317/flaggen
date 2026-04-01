import argparse
from dataclasses import dataclass
from fractions import Fraction
from json import loads
from pathlib import Path

from PIL import Image, ImageDraw, ImageColor


@dataclass
class Element:
    fractional_width: Fraction
    fraction_height: Fraction

    fractional_pos_x: Fraction
    fractional_pos_y: Fraction


@dataclass
class Rectangle(Element):
    color: str

    @staticmethod
    def stripe():
        ...


@dataclass
class Flag:
    aspect_ratio: tuple[int, int]
    elements: list[Element]


def _draw_rectangle(canvas: ImageDraw.ImageDraw, image_width: int, image_height: int, rectangle: Rectangle):
    concrete_width = image_width * rectangle.fractional_width
    concrete_height = image_height * rectangle.fraction_height

    concrete_x = image_width * rectangle.fractional_pos_x
    concrete_y = image_height * rectangle.fractional_pos_y

    color = ImageColor.getrgb(rectangle.color)

    canvas.rectangle([concrete_x, concrete_y, concrete_x + concrete_width, concrete_y + concrete_height], fill=color)
    


def draw_flag(size: tuple[int, int], flag: Flag):
    aspect_height, aspect_width = flag.aspect_ratio
    size_width, size_height = size
    
    image = Image.new("RGBA", (aspect_width * size_width, aspect_height * size_height))
    canvas = ImageDraw.Draw(image)

    for element in flag.elements:
        if isinstance(element, Rectangle):
            _draw_rectangle(canvas, image.width, image.height, element)
    
    return image


def main():
    parser = argparse.ArgumentParser(prog="flaggen", description="flaggen draws flags.")
    
    parser.add_argument("flag_path", type=Path)
    parser.add_argument("-s", "--size", type=int, default=100)
    parser.add_argument("-o", "--output", type=Path, default=Path("flag.png"))
    parser.add_argument("-p", "--preview", action="store_true")
    
    request = parser.parse_args()
        
    flag_data = loads(request.flag_path.read_text(encoding="UTF-8"))

    aspect_ratio = tuple(int(number) for number in flag_data["aspect-ratio"].split(":"))
    elements = []
    
    for element_data in flag_data["elements"]:
        if element_data["element-name"] == "rectangle":
            area_data = element_data["fractional-area"]
            position_data = element_data["fractional-position"]

            width, height = Fraction(area_data[0]), Fraction(area_data[1])
            x, y = Fraction(position_data[0]), Fraction(position_data[1])
            color = element_data["color"]

            elements.append(Rectangle(width, height, x, y, color))

    flag = Flag(aspect_ratio, elements)
    
    size = request.size
    flag_image = draw_flag((size, size), flag)
    flag_image.save(request.output)

    if request.preview:
        flag_image.show()


if __name__ == "__main__":
    main()
