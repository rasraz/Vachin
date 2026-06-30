#!/bin/bash
set -e

INSTALL_DIR="${1:-$HOME/Library/Application Support/kbm-clip}"
SERVICES_DIR="$HOME/Library/Services"
BIN_DIR="$HOME/bin"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing keyboard-mapper to: $INSTALL_DIR"

mkdir -p "$INSTALL_DIR" "$BIN_DIR"

cp "$SCRIPT_DIR/keyboard_mapper_mac.py" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/kbm-clip_mac.sh" "$INSTALL_DIR/"

chmod +x "$INSTALL_DIR/keyboard_mapper_mac.py"
chmod +x "$INSTALL_DIR/kbm-clip_mac.sh"

ln -sf "$INSTALL_DIR/kbm-clip_mac.sh" "$BIN_DIR/kbm-clip"
ln -sf "$INSTALL_DIR/kbm-clip_mac.sh" "$BIN_DIR/kbm-clip.sh"

echo "Creating Services shortcut..."

WORKFLOW_DIR="$SERVICES_DIR/kbm-clip.workflow"
mkdir -p "$WORKFLOW_DIR/Contents"

# document.wflow - the Automator workflow XML
cat > "$WORKFLOW_DIR/Contents/document.wflow" << WFEOLF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
 "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>AMApplicationBuild</key>
	<string></string>
	<key>AMApplicationVersion</key>
	<string>2.10</string>
	<key>AMDocumentVersion</key>
	<string>2</string>
	<key>actions</key>
	<array>
		<dict>
			<key>action</key>
			<dict>
				<key>AMAccepts</key>
				<dict>
					<key>Container</key>
					<string>AppleEvents</string>
					<key>Optional</key>
					<true/>
					<key>Types</key>
					<array>
						<string>NSStringPboardType</string>
					</array>
				</dict>
				<key>AMActionVersion</key>
				<string>1.0</string>
				<key>AMApplication</key>
				<string>/Applications/Automator.app</string>
				<key>AMParameterProperties</key>
				<dict>
					<key>COMMAND</key>
					<dict>
						<key>AMControllerKey</key>
						<string>editorController</string>
						<key>AMParameterKey</key>
						<string>command</string>
						<key>AMParameterName</key>
						<string>Shell</string>
					</dict>
					<key>inputMethod</key>
					<dict>
						<key>AMControllerKey</key>
						<string>editorController</string>
						<key>AMParameterKey</key>
						<string>inputMethod</string>
						<key>AMParameterName</key>
						<string>Shell</string>
					</dict>
					<key>source</key>
					<dict>
						<key>AMControllerKey</key>
						<string>editorController</string>
						<key>AMParameterKey</key>
						<string>source</string>
						<key>AMParameterName</key>
						<string>Shell</string>
					</dict>
				</dict>
				<key>BundleIdentifier</key>
				<string>com.apple.Automator.RunShellScript</string>
				<key>CFBundleVersion</key>
				<string>1.0</string>
				<key>command</key>
				<string>/bin/bash</string>
				<key>controllable</key>
				<false/>
				<key>inputMethod</key>
				<string>to stdin</string>
				<key>isVersionDesc</key>
				<false/>
				<key>name</key>
				<string>Run Shell Script</string>
				<key>parameters</key>
				<dict>
					<key>COMMAND</key>
					<string>/bin/bash</string>
					<key>inputMethod</key>
					<string>to stdin</string>
					<key>source</key>
					<string>python3 "$INSTALL_DIR/kbm-clip_mac.sh"</string>
				</dict>
				<key>source</key>
				<string>python3 "$INSTALL_DIR/kbm-clip_mac.sh"</string>
				<key>type</key>
				<string>action</string>
			</dict>
		</dict>
	</array>
</dict>
</plist>
WFEOLF

# Info.plist - registers the service
cat > "$WORKFLOW_DIR/Contents/Info.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
 "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>NSServices</key>
	<array>
		<dict>
			<key>NSMessage</key>
			<string>runWorkflowAsService</string>
			<key>NSMenuItem</key>
			<dict>
				<key>default</key>
				<string>Convert Keyboard Layout</string>
			</dict>
			<key>NSRequiredContext</key>
			<dict>
				<key>NSSelectionFilter</key>
				<string>NSSelectionFilterContainsItem</string>
			</dict>
			<key>NSSendTypes</key>
			<array>
				<string>NSStringPboardType</string>
			</array>
		</dict>
	</array>
	<key>CFBundleIdentifier</key>
	<string>com.user.kbm-clip.service</string>
	<key>CFBundleName</key>
	<string>kbm-clip</string>
	<key>CFBundleVersion</key>
	<string>1</string>
</dict>
</plist>
EOF

echo "Setting keyboard shortcut: Ctrl+Shift+T..."

# Register the shortcut via defaults
defaults write pbs NSServicesStatus -dict-add \
  "com.user.kbm-clip.service" \
  -dict \
  keyEquivalent "^T" \
  keyModifierFlags 768

/System/Library/CoreServices/pbs -flush

echo ""
echo "Done."
echo ""
echo "If shortcut doesn't work:"
echo "  System Preferences -> Keyboard -> Shortcuts -> Services"
echo "  Find 'Convert Keyboard Layout', set Ctrl+Shift+T"
echo ""
echo "To uninstall:"
echo "  rm -rf '$INSTALL_DIR' '$BIN_DIR/kbm-clip' '$WORKFLOW_DIR'"
echo "  defaults delete pbs NSServicesStatus"
echo "  /System/Library/CoreServices/pbs -flush"
