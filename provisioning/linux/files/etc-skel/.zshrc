#!/bin/bash
# Managed by Salt - Placed once if empty, not upkept
# ~/.zshrc || /etec/skel/.zshrc

# Let useroverride first
if [ -f "$HOME"/.zshrc.local ]; then
	# shellcheck disable=SC1091
	. "$HOME"/.zshrc.local
fi

# Base
if [ -f /etc/zshrc ]; then
	# shellcheck disable=SC1091
	. /etc/zshrc
fi
