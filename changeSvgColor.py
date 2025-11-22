import xml.etree.ElementTree as ET
import os

def changeSvgColor(path, new_color, save_path, fn):
    tree = ET.parse(path)
    root = tree.getroot()
    root.set("fill", new_color)
    tree.write(os.path.join(save_path, new_color, fn))


def changeSvgsColor(path, new_color):
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    try:
        os.mkdir(os.path.join(path, new_color))
    except FileExistsError:
        pass
    for filename in os.listdir(os.path.join(path, "origin")):
        if filename.endswith(".svg"):
            changeSvgColor(os.path.join(path, "origin", filename), new_color, path, filename)

# changeSvgsColor("./BootstrapIcons", "white")

if __name__ == '__main__':
    changeSvgsColor(input("请输入path："), input("请输入new_color："))