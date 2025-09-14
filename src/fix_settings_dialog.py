import os
import shutil

# Paths
src_file = os.path.join('src', 'settings_dialog_new.py')
dst_file = os.path.join('src', 'settings_dialog.py')

# Make a backup
backup_file = os.path.join('src', 'settings_dialog.py.bak')
if os.path.exists(dst_file):
    shutil.copy2(dst_file, backup_file)

# Replace the file
shutil.copy2(src_file, dst_file)

print(f"Successfully replaced {dst_file}. Backup saved as {backup_file}")
