import logging
from pynput import keyboard

# Configure the logging setup to save data into 'key_log.txt'
logging.basicConfig(
    filename="key_log.txt", 
    level=logging.DEBUG, 
    format="%(message)s"
)

# A set to keep track of all keys currently held down
current_keys = set()

# A flag to track if a modifier key was used in a combination
modifier_used_in_combo = False

# Define modifier keys
MODIFIERS = {
    keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r,
    keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r,
    keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r,
    keyboard.Key.cmd, keyboard.Key.cmd_l, keyboard.Key.cmd_r
}

def get_clean_name(key):
    """Helper function to convert a raw key into a clean string name."""
    try:
        # If a modifier is held, use virtual key code (vk) to get the clean character
        if any(mod in current_keys for mod in MODIFIERS) and hasattr(key, 'vk'):
            if 65 <= key.vk <= 90:
                return chr(key.vk).lower()
        if key.char is not None:
            return key.char
    except AttributeError:
        pass
    
    # Strip the 'Key.' prefix for special buttons
    name = str(key).replace("Key.", "")
    if name in ["ctrl_l", "ctrl_r"]: return "ctrl"
    if name in ["shift_l", "shift_r"]: return "shift"
    if name in ["alt_l", "alt_r"]: return "alt"
    if name in ["cmd_l", "cmd_r"]: return "cmd"
    return name

def on_press(key):
    global modifier_used_in_combo
    
    # Prevent OS auto-repeat spam
    if key not in current_keys:
        current_keys.add(key)
        
        # If it's just a modifier key being pressed down, wait to see if a shortcut follows
        if key in MODIFIERS:
            return

        key_name = get_clean_name(key)
        active_modifiers = [get_clean_name(mod) for mod in MODIFIERS if mod in current_keys]
        
        if active_modifiers:
            # Mark that a modifier was used, so it won't log by itself on release
            modifier_used_in_combo = True
            unique_mods = sorted(list(set(active_modifiers)))
            combination = "+".join(unique_mods) + f"+{key_name}"
            logging.info(f"Key pressed: {combination}")
        else:
            # Regular standalone key press
            logging.info(f"Key pressed: {key_name}")

def on_release(key):
    global modifier_used_in_combo
    
    # If a modifier is released and it was NOT part of a shortcut, log it now
    if key in MODIFIERS:
        if not modifier_used_in_combo and key in current_keys:
            key_name = get_clean_name(key)
            logging.info(f"Key pressed: {key_name}")
        
        # Reset the flag once all keys/modifiers are released
        if key in current_keys:
            current_keys.remove(key)
        if not any(mod in current_keys for mod in MODIFIERS):
            modifier_used_in_combo = False
        return

    # Clean up non-modifier keys from the active set
    if key in current_keys:
        current_keys.remove(key)
        
    # Press 'Esc' to safely stop the script
    if key == keyboard.Key.esc:
        print("\n[INFO] Escape key pressed. Stopping logger...")
        return False

# Initialize and start the keyboard listener
print("[INFO] Logger is running... Press 'Esc' at any time to stop and save.")
with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()
