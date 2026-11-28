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

display_help_message () {
    cat << EOM

NAME
    development.sh - Set a development environment for anki-github-markdown

DESCRIPTION
    -h, --help      Display help message
    -d, --delete    Delete addon development folder from the anki app

EOM
}

delete_addon_folder () {
    printf "Deleting addon folder if exists...\n"
    rm -rf "$ANKI_ADDONS_FOLDER/$ADDON_FOLDER_NAME"
}

create_symlink () {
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
