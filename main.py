import os
import json
import shutil
import subprocess
from pathlib import Path
from PyQt6.QtCore import QThread, pyqtSignal

SETTINGS_FILE = "packer_settings.json"

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_settings(settings):
    with open(SETTINGS_FILE, 'w') as f:
        json.dump(settings, f, indent=2)

class PackWorker(QThread):
    log_signal      = pyqtSignal(str)
    progress_signal = pyqtSignal(int, int)
    finished_signal = pyqtSignal(bool)

    def __init__(self, gdre_path, godot_version, mod_name,
                 output_dir, proj_dir, selected_files, compile_gd):
        super().__init__()
        self.gdre_path      = gdre_path
        self.godot_version  = godot_version
        self.mod_name       = mod_name if mod_name.endswith('.pck') else mod_name + '.pck'
        self.output_dir     = Path(output_dir)
        self.proj_dir       = Path(proj_dir)
        self.selected_files = selected_files
        self.compile_gd     = compile_gd
        self.staging_dir    = self.output_dir / 'mod_staging_temp'

    def _cmd(self, cmd):
        self.log_signal.emit('  $ ' + ' '.join(str(c) for c in cmd))
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            self.log_signal.emit('  ! ' + result.stderr.strip())
        return result

    def run(self):
        try:
            if self.staging_dir.exists():
                shutil.rmtree(self.staging_dir)
            self.staging_dir.mkdir(parents=True, exist_ok=True)

            total = len(self.selected_files)
            self.log_signal.emit(f'Packing {self.mod_name}  ({total} files)')
            self.log_signal.emit('─' * 56)
            self.progress_signal.emit(0, total)

            for idx, rel_path in enumerate(self.selected_files):
                source = self.proj_dir / rel_path
                dest   = self.staging_dir / rel_path
                if not source.is_file():
                    self.progress_signal.emit(idx + 1, total)
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                if source.suffix == '.gd' and self.compile_gd:
                    self.log_signal.emit(f'  compile  {rel_path}')
                    self._cmd([
                        self.gdre_path, '--headless',
                        f'--compile={source}',
                        f'--bytecode={self.godot_version}',
                        f'--output={self.staging_dir}'
                    ])
                    gdc = self.staging_dir / Path(rel_path).with_suffix('.gdc')
                    if not gdc.exists():
                        fallback = self.staging_dir / source.with_suffix('.gdc').name
                        if fallback.exists():
                            shutil.move(str(fallback), str(gdc))
                        else:
                            self.log_signal.emit(f'  ! compile failed: {rel_path}')
                else:
                    self.log_signal.emit(f'  copy     {rel_path}')
                    shutil.copy2(source, dest)

                self.progress_signal.emit(idx + 1, total)

            self.log_signal.emit('\nFinalizing .pck ...')
            out = self.output_dir / self.mod_name
            self._cmd([
                self.gdre_path, '--headless',
                f'--pck-create={self.staging_dir}',
                f'--output={out}',
                '--pck-version=2',
                f'--pck-engine-version={self.godot_version}'
            ])
            shutil.rmtree(self.staging_dir)
            self.log_signal.emit(f'\n✓  {out}')
            self.finished_signal.emit(True)
        except Exception as e:
            self.log_signal.emit(f'\n✗  {e}')
            self.finished_signal.emit(False)