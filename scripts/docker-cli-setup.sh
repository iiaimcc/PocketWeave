#!/bin/bash
# Setup script to enable running 'pocketweave' CLI commands via Docker

# Default image name (built from this repository)
POCKETWEAVE_CLI_IMAGE="${POCKETWEAVE_CLI_IMAGE:-pocketweave:local}"


pocketweave() {
    local IMAGE_NAME="${POCKETWEAVE_CLI_IMAGE}"
    local GPU_FLAG=""
    
    # Check that the selected image has already been built locally
    if ! docker image inspect "${IMAGE_NAME}" >/dev/null 2>&1; then
        echo "Image ${IMAGE_NAME} is missing; build it from this repository first." >&2
        return 1
    fi
    
    # GPU support (set POCKETWEAVE_NO_GPU=1 to disable)
    if [ -z "${POCKETWEAVE_NO_GPU}" ]; then
        GPU_FLAG="--gpus all"
    fi
    
    TTY_FLAG=""
    if [ -t 0 ]; then
        TTY_FLAG="-it"
    else
        TTY_FLAG="-i"
    fi
    
    USER_ID=$(id -u)
    GROUP_ID=$(id -g)
    
    local SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
    local POCKETWEAVE_DIR="$SCRIPT_DIR"
    
    local FILE_ARGS=("--protein_file" "--ligand_file" "--pharmacophore_file" "--output_dir" "--checkpoint")
    declare -A MOUNT_DIRS
    local PREV_ARG=""
    
    for arg in "$@"; do
        local is_file_arg=false
        for file_arg in "${FILE_ARGS[@]}"; do
            [[ "$PREV_ARG" == "$file_arg" ]] && is_file_arg=true && break
        done
        
        # If absolute path, mount its parent directory
        if [[ "$is_file_arg" == true ]] && [[ "$arg" == /* ]] && [[ "$arg" != "$POCKETWEAVE_DIR"/* ]]; then
            local parent_dir="$(dirname "$arg")"
            # Mark as writable if output_dir, else read-only
            if [[ "$PREV_ARG" == "--output_dir" ]]; then
                MOUNT_DIRS["$parent_dir"]="rw"
            else
                MOUNT_DIRS["$parent_dir"]="ro"
            fi
        fi
        PREV_ARG="$arg"
    done
    
    # Build volume mounts
    local VOLUME_ARGS=(-v "$POCKETWEAVE_DIR:/workspace")
    for dir in "${!MOUNT_DIRS[@]}"; do
        VOLUME_ARGS+=(-v "$dir:$dir:${MOUNT_DIRS[$dir]}")
    done
    
    # Run the command in Docker
    docker run ${GPU_FLAG} --rm ${TTY_FLAG} \
      --user ${USER_ID}:${GROUP_ID} \
      -e DGLBACKEND=pytorch \
      -e HOME=/tmp \
      "${VOLUME_ARGS[@]}" \
      -w /workspace \
      ${IMAGE_NAME} \
      "$@"
}

# Export the function so it's available in the shell
export -f pocketweave
