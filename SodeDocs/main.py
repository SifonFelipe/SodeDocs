from pathlib import Path
from pkgutil import walk_packages
import importlib

class Module:
    """
    Represents a folder with files in it.
    __init__.py must be inside the folder to be considered as module
    """
    def __init__(self, fullname: str, parent, path: Path, docstring: str):
        self.fullname = fullname          # value given in walk_packages
        self.parent = parent              # another parent
        self.path = path                  # Path object
        self.docstring = docstring or ""

    @property
    def name(self):
        return self.fullname.split('.')[-1]

    def __str__(self):
        parent_name = self.parent.name if self.parent else ""
        return f"{parent_name}/{self.name}"

class File:
    """
    Represents a file in the project.
    """
    def __init__(self, fullname: str, module: Module, path: Path, funcs: list):
        self.fullname = fullname  # "project.app.view"
        self.module = module      # module parent
        self.path = Path(path).with_suffix(".py")
        self.funcs = funcs        # funcs inside the file --> #TODO funcs class

    def __str__(self):
        return f"Module: {self.module.fullname if self.module else None} - Path: {self.path} - Funcs: {self.funcs}"

# --- config ---
directory_to_analize = "project"
project_module = importlib.import_module(directory_to_analize)
project_path = Path(directory_to_analize).resolve()

# mapping for fast lookup
module_map = {}   # fullname -> Module
files = []        # Files

# Root Module (project)
root = Module(
    fullname=project_module.__name__,
    parent=None,
    path=project_path,
    docstring=project_module.__doc__ or ""
)
module_map[root.fullname] = root

# recursive loop inside the project, only python files/modules
for pkg in walk_packages(project_module.__path__, project_module.__name__ + "."):
    print(pkg)
    fullname = pkg.name  # project.app.view
    parts = fullname.split('.')

    # parent module
    if len(parts) > 1:
        parent_fullname = ".".join(parts[:-1])   # "project.app"
    else:
        parent_fullname = None

    # if pkg, create Module
    if pkg.ispkg:
        if fullname not in module_map:
            # getting docstring
            doc = ""
            try:
                m = importlib.import_module(fullname)
                doc = getattr(m, "__doc__", "") or ""
            except Exception:
                doc = ""

            parent = module_map.get(parent_fullname)
            path = Path(*fullname.split('.'))  # project/app
            module_map[fullname] = Module(
                fullname=fullname,
                parent=parent,
                path=project_path.joinpath(*parts[1:]) if parts[0] == project_module.__name__ else Path(*parts),
                docstring=doc
            )
    else:
        parent = module_map.get(parent_fullname)
        path = Path(*parts)   # project/app/views
        files.append(
            File(
                fullname=fullname,
                module=parent,
                path=project_path.joinpath(*parts[1:]) if parts[0] == project_module.__name__ else Path(*parts), funcs=[]
            )
        )


# --- show results ---
print("\nModules:")
for k, mod in module_map.items():
    print(f"{k} -> parent: {mod.parent.fullname if mod.parent else None} - path: {mod.path}")

print("\nFiles:")
for f in files:
    print(f)
