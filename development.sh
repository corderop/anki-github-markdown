#!/bin/bash

case "$(uname -s)" in
    Darwin)
        ANKI_ADDONS_FOLDER="$HOME/Library/Application Support/Anki2/addons21"
        ;;
    Linux)
        ANKI_ADDONS_FOLDER="${XDG_DATA_HOME:-$HOME/.local/share}/Anki2/addons21"
        ;;
    *)
        printf "Unsupported OS: %s\n" "$(uname -s)"
        exit 1
        ;;
esac
ADDON_FOLDER_NAME="anki-github-markdown-development"
PACKAGE_FILE="anki-github-markdown.ankiaddon"

display_help_message () {
    cat << EOM

NAME
    development.sh - Set a development environment for anki-github-markdown

DESCRIPTION
    -h, --help      Display help message
    -d, --delete    Delete addon development folder from the anki app
    -v, --vendor    Vendor the addon dependencies pinned in uv.lock into the
                    addon, without touching the anki app
    -p, --package   Vendor the dependencies and build $PACKAGE_FILE,
                    the file to install in Anki or upload to AnkiWeb

EOM
}

delete_addon_folder () {
    printf "Deleting addon folder if exists...\n"
    rm -rf "$ANKI_ADDONS_FOLDER/$ADDON_FOLDER_NAME"
}

vendor_dependencies () {
    # Does nothing if the vendored dependencies are already up to date.
    uv run python scripts/vendor.py || exit 1
}

package_addon () {
    vendor_dependencies
    printf "Building %s...\n" "$PACKAGE_FILE"
    rm -f "$PACKAGE_FILE"
    # An .ankiaddon file is a zip of the addon folder's contents. meta.json holds
    # the user's addon config, written by Anki in the development install.
    (cd src && zip -r -q "../$PACKAGE_FILE" . -x "*__pycache__*" "*.pyc" "meta.json")
    # Anki refuses to install an .ankiaddon from a file without a manifest.json
    # ("Invalid add-on manifest"). "package" is the folder name Anki installs to.
    manifest_dir="$(mktemp -d)"
    human_version=""
    if [ -n "$VERSION" ]; then
        human_version=",
    \"human_version\": \"$VERSION\""
    fi
    cat > "$manifest_dir/manifest.json" << EOM
{
    "package": "anki-github-markdown",
    "name": "Anki GitHub Markdown",
    "mod": $(date +%s)$human_version
}
EOM
    zip -j -q "$PACKAGE_FILE" "$manifest_dir/manifest.json"
    rm -rf "$manifest_dir"
}

create_symlink () {
    vendor_dependencies
    delete_addon_folder
    printf "Creating symlink to anki folder...\n"
    ln -s "$PWD/src/" "$ANKI_ADDONS_FOLDER/$ADDON_FOLDER_NAME"
}

main () {
    case "$1" in
        -h|--help)
            display_help_message
            exit 0
            ;;
        -d|--delete)
            delete_addon_folder
            exit 0
            ;;
        -v|--vendor)
            vendor_dependencies
            exit 0
            ;;
        -p|--package)
            package_addon
            exit 0
            ;;
        *)
            if [ -z "$1" ]; then
                create_symlink
                exit 0
            fi

            printf "Invalid argument: $1"
            exit 1
            ;;
    esac
}

main "$@"
