import re
from dataclasses import dataclass, field

import questionary


@dataclass
class Dependency:
    """
    Represents a dependency for the CMake project."""
    name: str
    version: str
    git_url: str


@dataclass
class ProjectSetup:
    """
    Represents the setup for a new CMake project.
    """

    project_name: str
    project_version: str
    cmake_minimum_version: str
    cpp_version: str
    executable_name: str
    directory_path: str
    dependencies: list[Dependency] = field(default_factory=list)


class Validators:
    """
    Contains static methods for validating user input in the project setup wizard.
    """
    NAME_PATTERN = r"[A-Za-z0-9_][A-Za-z0-9_.+-]*"

    @staticmethod
    def not_empty(value: str) -> bool:
        if not value.strip():
            raise questionary.ValidationError(message="This field cannot be empty.")
        return True

    @staticmethod
    def validate_name(name: str) -> bool:
        if re.fullmatch(Validators.NAME_PATTERN, name):
            return True
        raise questionary.ValidationError(
            message="Names must start with a letter, number, or underscore and contain "
            "only letters, numbers, underscores, dots, plus signs, or hyphens."
        )

    @staticmethod
    def validate_link_target_name(name: str) -> bool:
        pattern = rf"{Validators.NAME_PATTERN}(?:::{Validators.NAME_PATTERN})*"
        if re.fullmatch(pattern, name):
            return True
        raise questionary.ValidationError(
            message="Enter a valid CMake target name (namespaced targets such as "
            "'Package::Target' are supported)."
        )

    @staticmethod
    def validate_cpp_version(version: str) -> bool:
        if version not in ["11", "14", "17", "20", "23", "26"]:
            raise questionary.ValidationError(
                message="C++ version must be one of: 11, 14, 17, 20, 23, 26."
            )
        return True

    @staticmethod
    def validate_git_url(url: str) -> bool:
        if (
            url.startswith(("http://", "https://", "git@"))
            and not any(character in url for character in ("\n", "\r", ";"))
        ):
            return True
        else:
            raise questionary.ValidationError(
                message="Invalid Git URL. It must start with 'http://', 'https://', or 'git@'."
            )

    @staticmethod
    def validate_cmake_version(version: str) -> bool:
        pattern = r"\d+\.\d+(?:\.\d+)?"
        if re.fullmatch(pattern, version):
            return True
        else:
            raise questionary.ValidationError(
                message="Invalid CMake version format. It should be in the format 'X.Y' (e.g., 3.10)."
            )

    @staticmethod
    def validate_project_version(version: str) -> bool:
        pattern = r"\d+\.\d+(?:\.\d+)?"
        if re.fullmatch(pattern, version):
            return True
        else:
            raise questionary.ValidationError(
                message="Invalid project version format. It should be in the format 'X.Y' (e.g., 1.0)."
            )

    @staticmethod
    def validate_git_tag(tag: str) -> bool:
        pattern = r"[A-Za-z0-9][A-Za-z0-9._/+@-]*"
        invalid_ref = (
            not re.fullmatch(pattern, tag)
            or tag == "@"
            or ".." in tag
            or "//" in tag
            or tag.endswith((".", "/"))
            or any(
                part.startswith(".") or part.endswith((".", ".lock"))
                for part in tag.split("/")
            )
        )
        if not invalid_ref:
            return True
        raise questionary.ValidationError(
            message="Enter a valid Git tag, branch, or commit reference."
        )

    @staticmethod
    def validate_directory_path(path: str) -> bool:
        if path.strip() and not any(character in path for character in ("\n", "\r", ";")):
            return True
        raise questionary.ValidationError(
            message="Enter a directory path without line breaks or semicolons."
        )


def cmake_bracket_argument(value: str) -> str:
    delimiter = "="
    while f"]{delimiter}]" in value:
        delimiter += "="
    return f"[{delimiter}[{value}]{delimiter}]"


class CMakeListsTXTGenerator:
    """
    Generates a CMakeLists.txt file based on the project setup.
    """

    def __init__(self, project_setup: ProjectSetup):
        self.project_setup = project_setup
        self.content = ""

    def add_cmake_minimum_required(self):
        self.content += f"cmake_minimum_required(VERSION {self.project_setup.cmake_minimum_version})\n"

    def add_project(self):
        self.content += f"project({self.project_setup.project_name} VERSION {self.project_setup.project_version})\n"

    def add_cpp_standard(self):
        self.content += f"set(CMAKE_CXX_STANDARD {self.project_setup.cpp_version})\n"
        self.content += "set(CMAKE_CXX_STANDARD_REQUIRED ON)\n"
        self.content += "set(CMAKE_CXX_EXTENSIONS OFF)\n"
        self.content += "set(CMAKE_EXPORT_COMPILE_COMMANDS ON)\n"

    def add_executable(self):
        source_patterns = [
            f"${{CMAKE_CURRENT_SOURCE_DIR}}/*{extension}"
            for extension in (".c", ".C", ".cc", ".cpp", ".cxx", ".c++")
        ]
        self.content += "file(GLOB_RECURSE EXECUTABLE_SOURCES\n"
        self.content += "".join(
            f'    "{pattern}"\n' for pattern in source_patterns
        )
        self.content += ")\n"
        self.content += (
            f"add_executable({self.project_setup.executable_name} "
            "${EXECUTABLE_SOURCES})\n"
        )

    def add_dependencies(self):
        self.content += "include(FetchContent)\n"
        for dependency in self.project_setup.dependencies:
            self.content += "FetchContent_Declare(\n"
            self.content += f"    {dependency.name}\n"
            self.content += (
                f"    GIT_REPOSITORY {cmake_bracket_argument(dependency.git_url)}\n"
            )
            self.content += (
                f"    GIT_TAG {cmake_bracket_argument(dependency.version)}\n"
            )
            self.content += ")\n"
        self.content += f"FetchContent_MakeAvailable({' '.join([dep.name for dep in self.project_setup.dependencies])})\n"

    def target_link_libraries(self):
        targets = []
        while True:
            add_target: bool = questionary.confirm(
                "Do you want to link a target library?"
            ).ask()
            if not add_target:
                break
            target_name: str = questionary.text(
                "Enter the target library name:",
                validate=Validators.validate_link_target_name,
            ).ask()
            targets.append(target_name)
        if targets:
            self.content += (
                f"target_link_libraries({self.project_setup.executable_name} "
                f"{' '.join(targets)})\n"
            )

    def generate(self):
        self.add_cmake_minimum_required()
        self.add_project()
        self.add_cpp_standard()
        self.add_executable()
        if self.project_setup.dependencies:
            self.add_dependencies()
            self.target_link_libraries()
        return self.content



class App:
    """
    The main application class for the CMakeLists.txt generator.
    """

    def project_setup_wizard(self):
        project_setup = ProjectSetup(
            project_name=questionary.text(
                "Enter the project name:", validate=Validators.validate_name
            ).ask(),
            project_version=questionary.text(
                "Enter the project version (e.g., 1.0):",
                validate=Validators.validate_project_version,
            ).ask(),
            cmake_minimum_version=questionary.text(
                "Enter the minimum CMake version (e.g., 3.10):",
                validate=Validators.validate_cmake_version,
            ).ask(),
            cpp_version=questionary.text(
                "Enter the C++ version (e.g., 11, 14, 17, 20):",
                validate=Validators.validate_cpp_version,
            ).ask(),
            executable_name=questionary.text(
                "Enter the name of the executable:", validate=Validators.validate_name
            ).ask(),
            directory_path=questionary.text(
                "Enter the directory containing the executable's source files:",
                validate=Validators.validate_directory_path,
            ).ask(),
            dependencies=self.get_dependencies(),
        )
        return project_setup

    def get_dependencies(self):
        dependencies: list[Dependency] = []
        while True:
            add_dependency: bool = questionary.confirm(
                "Do you want to add a dependency? If not, press Enter."
            ).ask()
            if not add_dependency:
                break
            name: str = questionary.text(
                "Enter the dependency name:", validate=Validators.validate_name
            ).ask()
            version: str = questionary.text(
                "Enter the dependency Git tag, branch, or commit:",
                validate=Validators.validate_git_tag,
            ).ask()
            git_url: str = questionary.text(
                "Enter the dependency Git URL:", validate=Validators.validate_git_url
            ).ask()
            dependencies.append(Dependency(name=name, version=version, git_url=git_url))

        return dependencies

    def run(self):
        project_setup = self.project_setup_wizard()
        generator = CMakeListsTXTGenerator(project_setup)
        cmake_content = generator.generate()
        if questionary.confirm("Do you want to save the generated CMakeLists.txt file?").ask():
            with open("CMakeLists.txt", "w") as f:
                f.write(cmake_content)
        else:
            print("Generated CMakeLists.txt content:")
            print(cmake_content)


if __name__ == "__main__":
    App().run()
