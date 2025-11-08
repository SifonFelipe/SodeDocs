from pathlib import Path
from pkgutil import walk_packages
import importlib

# files .py
# directory = Path(f"{directory_to_analize}")
# print(list(directory.glob('**/*.py')))

class Module:
    """
    Module represents folders inside the project
    project/app/view.py
            ^^^ this would be a module (also)
    """

    def __init__(self, parent, path, docstring):
        self.parent = parent
        self.path = path
        self.docstring = docstring

    @property
    def name(self):
        """
        Gets Module name, parsing the last item in the path
        """
        dir_path = str(self.path)
        dir_name = dir_path.rsplit('/', maxsplit=1)[-1]
        return dir_name

    def __str__(self):
        return f"Parent: {self.parent} - Path: {self.path} - Name: {self.name}"


class File:
    """
    File represents a file in the project
    project/app/view.py
                ^^^^ this would be a File
    """

    def __init__(self, module, path, funcs):
        self.module = module
        self.path = path
        self.funcs = funcs

    def __str__(self):
        return f"Module: {self.module} - Path: {self.path} - Funcs: {self.funcs}"


directory_to_analize = "project"
project_module = importlib.import_module(directory_to_analize)

modules = []
files = []

for pkg in walk_packages(project_module.__path__, project_module.__name__ + '.'):
    parent = pkg.name.rsplit('.')[-2]

    if pkg.ispkg:
        modules.append(
            Module(
                parent=parent,
                path=pkg.name.replace('.', '/'),
                docstring=""
            )
        )
    else:
        files.append(
            File(
                module=parent,
                path=pkg.name.replace('.', '/'),
                funcs=[]
            )
        )

print("\n\nFiles:\n")
for file in files:
    print(file)

print("\n\nModules:\n")
for module in modules:
    print(module)
