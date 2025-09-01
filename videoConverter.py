import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import ffmpeg
import os
import threading
from pathlib import Path

class VideoConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Converter - H.264 (GPU/CPU)")
        self.root.geometry("750x700")
        self.root.resizable(True, True)
        
        # Variables
        self.input_files = []
        self.output_folder = ""
        self.is_converting = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Video Converter - GPU/CPU", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Hardware acceleration section
        hw_frame = ttk.LabelFrame(main_frame, text="Hardware Acceleration", padding="10")
        hw_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.hw_accel_var = tk.StringVar(value="cpu")
        ttk.Radiobutton(hw_frame, text="CPU Only", variable=self.hw_accel_var, value="cpu").pack(side=tk.LEFT)
        ttk.Radiobutton(hw_frame, text="NVIDIA GPU (NVENC)", variable=self.hw_accel_var, value="gpu").pack(side=tk.LEFT, padx=(15, 0))
        
        # Input files section
        ttk.Label(main_frame, text="Input Files:", font=('Arial', 10, 'bold')).grid(
            row=2, column=0, sticky=tk.W, pady=(0, 5))
        
        # Input files listbox
        listbox_frame = ttk.Frame(main_frame)
        listbox_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        listbox_frame.columnconfigure(0, weight=1)
        listbox_frame.rowconfigure(0, weight=1)
        
        self.files_listbox = tk.Listbox(listbox_frame, height=6)
        self.files_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar for listbox
        scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=self.files_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.files_listbox.configure(yscrollcommand=scrollbar.set)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=4, column=0, columnspan=3, pady=(0, 20))
        
        ttk.Button(buttons_frame, text="Add Files", command=self.add_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Remove Selected", command=self.remove_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Clear All", command=self.clear_all).pack(side=tk.LEFT)
        
        # Output folder section
        ttk.Label(main_frame, text="Output Folder:", font=('Arial', 10, 'bold')).grid(
            row=5, column=0, sticky=tk.W, pady=(0, 5))
        
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        output_frame.columnconfigure(0, weight=1)
        
        self.output_entry = ttk.Entry(output_frame)
        self.output_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(output_frame, text="Browse", command=self.browse_output).grid(row=0, column=1)
        
        # Quality settings section
        ttk.Label(main_frame, text="Conversion Settings:", font=('Arial', 10, 'bold')).grid(
            row=7, column=0, sticky=tk.W, pady=(0, 10))
        
        settings_frame = ttk.LabelFrame(main_frame, text="Quality & Options", padding="10")
        settings_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        settings_frame.columnconfigure(1, weight=1)
        
        # Quality selection
        ttk.Label(settings_frame, text="Quality:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.quality_var = tk.StringVar(value="medium")
        quality_combo = ttk.Combobox(settings_frame, textvariable=self.quality_var,
                                   values=["low", "medium", "high"], state="readonly", width=15)
        quality_combo.grid(row=0, column=1, sticky=tk.W, pady=2)
        
        # CRF value (advanced)
        ttk.Label(settings_frame, text="CRF Value:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.crf_var = tk.StringVar(value="23")
        crf_spinbox = ttk.Spinbox(settings_frame, from_=15, to=35, textvariable=self.crf_var, width=15)
        crf_spinbox.grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # Preset selection
        ttk.Label(settings_frame, text="Encoding Speed:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.preset_var = tk.StringVar(value="medium")
        preset_combo = ttk.Combobox(settings_frame, textvariable=self.preset_var,
                                  values=["ultrafast", "superfast", "veryfast", "faster", "fast", 
                                         "medium", "slow", "slower", "veryslow"], 
                                  state="readonly", width=15)
        preset_combo.grid(row=2, column=1, sticky=tk.W, pady=2)
        
        # Resolution options
        ttk.Label(settings_frame, text="Resolution:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.resolution_var = tk.StringVar(value="Keep Original")
        resolution_combo = ttk.Combobox(settings_frame, textvariable=self.resolution_var,
                                      values=["Keep Original", "1920x1080", "1280x720", "854x480", "640x360"],
                                      state="readonly", width=15)
        resolution_combo.grid(row=3, column=1, sticky=tk.W, pady=2)
        
        # FPS options
        ttk.Label(settings_frame, text="Frame Rate:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.fps_var = tk.StringVar(value="Keep Original")
        fps_combo = ttk.Combobox(settings_frame, textvariable=self.fps_var,
                               values=["Keep Original", "60", "30", "24", "15"],
                               state="readonly", width=15)
        fps_combo.grid(row=4, column=1, sticky=tk.W, pady=2)
        
        # Progress section
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="10")
        progress_frame.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.StringVar(value="Ready")
        self.progress_label = ttk.Label(progress_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=0, column=0, sticky=tk.W)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate')
        self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Convert button
        self.convert_button = ttk.Button(main_frame, text="Start Conversion", 
                                       command=self.start_conversion, style='Accent.TButton')
        self.convert_button.grid(row=10, column=0, columnspan=3, pady=(0, 10))
        
        # Status bar
        self.status_var = tk.StringVar(value="No files selected")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=11, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Bind events
        self.quality_var.trace('w', self.update_crf_from_quality)
        
    def update_crf_from_quality(self, *args):
        quality_crf = {
            "low": "28",
            "medium": "23", 
            "high": "18"
        }
        self.crf_var.set(quality_crf.get(self.quality_var.get(), "23"))
        
    def add_files(self):
        files = filedialog.askopenfilenames(
            title="Select Video Files",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm"),
                ("All files", "*.*")
            ],
            initialdir=os.path.expanduser("~")  # Start in home directory
        )
        
        for file in files:
            if file not in self.input_files:
                # Normalize the path to handle Unicode
                normalized_file = os.path.normpath(file)
                self.input_files.append(normalized_file)
                self.files_listbox.insert(tk.END, os.path.basename(normalized_file))
        
        self.update_status()
        
    def remove_selected(self):
        selection = self.files_listbox.curselection()
        if selection:
            for index in reversed(selection):
                self.files_listbox.delete(index)
                self.input_files.pop(index)
            self.update_status()
        else:
            messagebox.showwarning("Warning", "Please select files to remove")
            
    def clear_all(self):
        self.files_listbox.delete(0, tk.END)
        self.input_files.clear()
        self.update_status()
        
    def browse_output(self):
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, folder)
            self.output_folder = folder
            
    def update_status(self):
        count = len(self.input_files)
        self.status_var.set(f"{count} file(s) selected")
        
    def start_conversion(self):
        if not self.input_files:
            messagebox.showerror("Error", "Please select video files to convert")
            return
            
        if not self.output_folder:
            messagebox.showerror("Error", "Please select an output folder")
            return
            
        # Disable buttons during conversion
        self.convert_button.config(state='disabled')
        self.is_converting = True
        
        # Start conversion in separate thread
        thread = threading.Thread(target=self.convert_videos)
        thread.daemon = True
        thread.start()
        
    def convert_videos(self):
        try:
            total_files = len(self.input_files)
            self.progress_bar['maximum'] = total_files
            
            for i, input_file in enumerate(self.input_files):
                if not self.is_converting:  # Check if user cancelled
                    break
                    
                # Update progress
                self.progress_var.set(f"Converting {i+1}/{total_files}: {os.path.basename(input_file)}")
                self.progress_bar['value'] = i
                
                # Generate output filename
                filename = os.path.basename(input_file)
                name, _ = os.path.splitext(filename)
                output_file = os.path.join(self.output_folder, f"{name}_converted.mp4")
                
                # Prepare conversion parameters
                self.convert_single_video(input_file, output_file)
                
            # Complete
            self.progress_bar['value'] = total_files
            self.progress_var.set("Conversion completed!")
            self.convert_button.config(state='normal')
            self.is_converting = False
            
            messagebox.showinfo("Success", f"Successfully converted {total_files} file(s)!")
            
        except Exception as e:
            self.progress_var.set("Error occurred!")
            self.convert_button.config(state='normal')
            self.is_converting = False
            messagebox.showerror("Error", f"Conversion failed: {str(e)}")
            
    def convert_single_video(self, input_file, output_file):
        try:
            # Check if GPU acceleration is selected
            use_gpu = self.hw_accel_var.get() == "gpu"
            
            if use_gpu:
                # GPU-accelerated conversion using NVENC
                self.convert_with_gpu(input_file, output_file)
            else:
                # CPU-based conversion (original method)
                self.convert_with_cpu(input_file, output_file)
                
        except Exception as e:
            # Add better error handling for Unicode paths
            error_message = str(e)
            if "cannot find the file specified" in error_message.lower():
                # Try to fix the path encoding issue
                try:
                    # Convert path to UTF-8 and try again
                    input_file_utf8 = input_file.encode('utf-8').decode('utf-8')
                    output_file_utf8 = output_file.encode('utf-8').decode('utf-8')
                    
                    if use_gpu:
                        self.convert_with_gpu(input_file_utf8, output_file_utf8)
                    else:
                        self.convert_with_cpu(input_file_utf8, output_file_utf8)
                except Exception as e2:
                    raise Exception(f"Conversion failed with Unicode path: {e2}")
            else:
                raise Exception(f"Error converting {input_file}: {e}")
    
    def convert_with_gpu(self, input_file, output_file):
        """Convert using NVIDIA GPU acceleration (NVENC) with Unicode support"""
        try:
            # Ensure paths are properly encoded
            input_file = os.path.normpath(input_file)
            output_file = os.path.normpath(output_file)
            
            # Input with GPU decoding (if supported)
            input_stream = ffmpeg.input(input_file)
            
            # Video and audio streams
            video = input_stream.video
            audio = input_stream.audio
            
            # Apply filters if needed
            if self.resolution_var.get() != "Keep Original":
                video = video.filter('scale', self.resolution_var.get())
                
            if self.fps_var.get() != "Keep Original":
                video = video.filter('fps', fps=int(self.fps_var.get()))
            
            # GPU encoding parameters
            output_params = {
                'vcodec': 'h264_nvenc',
                'preset': 'p4',
                'profile': 'main',
                'rc': 'vbr',
                'cq': int(self.crf_var.get()),
                'b:v': '0',
                'acodec': 'aac',
                'audio_bitrate': '128k'
            }
            
            # Run conversion with proper error handling
            (
                ffmpeg
                .output(video, audio, output_file, **output_params)
                .overwrite_output()
                .run(quiet=True, overwrite_output=True)
            )
            
        except ffmpeg.Error as e:
            # Fallback to CPU if GPU fails
            print(f"GPU encoding failed, falling back to CPU: {e}")
            self.convert_with_cpu(input_file, output_file)
        except Exception as e:
            raise Exception(f"GPU conversion failed: {e}")

    def convert_with_cpu(self, input_file, output_file):
        """Convert using CPU with Unicode support"""
        try:
            # Ensure paths are properly encoded
            input_file = os.path.normpath(input_file)
            output_file = os.path.normpath(output_file)
            
            # Build FFmpeg command
            stream = ffmpeg.input(input_file)
            
            # Video filters
            video = stream.video
            audio = stream.audio
            
            # Apply resolution filter if specified
            if self.resolution_var.get() != "Keep Original":
                video = video.filter('scale', self.resolution_var.get())
                
            # Apply FPS filter if specified
            if self.fps_var.get() != "Keep Original":
                video = video.filter('fps', fps=int(self.fps_var.get()))
            
            # Output parameters
            output_params = {
                'vcodec': 'libx264',
                'crf': int(self.crf_var.get()),
                'preset': self.preset_var.get(),
                'acodec': 'aac',
                'audio_bitrate': '128k'
            }
            
            # Run conversion with proper error handling
            (
                ffmpeg
                .output(video, audio, output_file, **output_params)
                .overwrite_output()
                .run(quiet=True, overwrite_output=True)
            )
            
        except ffmpeg.Error as e:
            # Try to get more detailed error information
            error_details = str(e.stderr.decode('utf-8') if hasattr(e, 'stderr') else '')
            raise Exception(f"FFmpeg error: {error_details}")
        except Exception as e:
            raise Exception(f"CPU conversion failed: {e}")

def main():
    root = tk.Tk()
    app = VideoConverterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()