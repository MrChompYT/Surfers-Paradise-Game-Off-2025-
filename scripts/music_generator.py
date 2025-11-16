import numpy as np
import wave
import struct
import random
import math

class SurfMusicGenerator:
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        self.duration = 120  # 2 minutes loop
        
    def generate_sine_wave(self, frequency, duration, amplitude=0.3):
        """Generate a sine wave at given frequency"""
        samples = int(self.sample_rate * duration)
        wave_data = []
        for i in range(samples):
            t = i / self.sample_rate
            value = amplitude * math.sin(2 * math.pi * frequency * t)
            wave_data.append(value)
        return np.array(wave_data)
    
    def apply_envelope(self, wave_data, attack=0.1, decay=0.1, sustain=0.7, release=0.2):
        """Apply ADSR envelope to wave"""
        samples = len(wave_data)
        envelope = np.ones(samples)
        
        attack_samples = int(attack * samples)
        decay_samples = int(decay * samples)
        release_samples = int(release * samples)
        sustain_samples = samples - attack_samples - decay_samples - release_samples
        
        # Attack
        for i in range(attack_samples):
            envelope[i] = i / attack_samples
        
        # Decay
        for i in range(decay_samples):
            idx = attack_samples + i
            envelope[idx] = 1.0 - (1.0 - sustain) * (i / decay_samples)
        
        # Sustain
        for i in range(sustain_samples):
            idx = attack_samples + decay_samples + i
            envelope[idx] = sustain
        
        # Release
        for i in range(release_samples):
            idx = attack_samples + decay_samples + sustain_samples + i
            envelope[idx] = sustain * (1.0 - i / release_samples)
        
        return wave_data * envelope
    
    def generate_chord(self, root_freq, chord_type='major', duration=1.0):
        """Generate a chord (multiple notes)"""
        # Chord intervals (in semitones from root)
        chord_intervals = {
            'major': [0, 4, 7],
            'minor': [0, 3, 7],
            'seventh': [0, 4, 7, 10],
            'sus4': [0, 5, 7]
        }
        
        intervals = chord_intervals.get(chord_type, [0, 4, 7])
        chord = np.zeros(int(self.sample_rate * duration))
        
        for interval in intervals:
            # Calculate frequency (12 semitones = octave, frequency doubles)
            freq = root_freq * (2 ** (interval / 12))
            wave = self.generate_sine_wave(freq, duration, amplitude=0.15)
            chord += wave[:len(chord)]
        
        return chord
    
    def generate_bass_line(self, duration):
        """Generate a surf-rock style bass line"""
        bass_notes = [
            82.41,   # E2
            87.31,   # F2
            98.00,   # G2
            110.00,  # A2
            123.47,  # B2
        ]
        
        beat_duration = 0.5  # Each note lasts 0.5 seconds
        num_beats = int(duration / beat_duration)
        
        bass_line = np.array([])
        
        for i in range(num_beats):
            # Create a walking bass pattern
            note_idx = i % len(bass_notes)
            note_freq = bass_notes[note_idx]
            
            note = self.generate_sine_wave(note_freq, beat_duration, amplitude=0.3)
            note = self.apply_envelope(note, attack=0.01, decay=0.05, sustain=0.6, release=0.1)
            
            bass_line = np.concatenate([bass_line, note])
        
        return bass_line[:int(self.sample_rate * duration)]
    
    def generate_lead_melody(self, duration):
        """Generate a surf-inspired lead melody"""
        # Pentatonic scale (surf music often uses this)
        scale_notes = [
            329.63,  # E4
            369.99,  # F#4
            415.30,  # G#4
            493.88,  # B4
            554.37,  # C#5
            659.25,  # E5
        ]
        
        melody = np.array([])
        note_duration = 0.25  # Faster melodic notes
        num_notes = int(duration / note_duration)
        
        for i in range(num_notes):
            # Create a wave-like melodic pattern
            if random.random() < 0.7:  # 70% chance to play a note
                note_idx = int(abs(math.sin(i * 0.3)) * (len(scale_notes) - 1))
                freq = scale_notes[note_idx]
                
                # Add vibrato (slight pitch variation)
                vibrato_rate = 5.0  # Hz
                vibrato_depth = 0.02
                
                samples = int(self.sample_rate * note_duration)
                note = np.zeros(samples)
                
                for j in range(samples):
                    t = j / self.sample_rate
                    vibrato = 1 + vibrato_depth * math.sin(2 * math.pi * vibrato_rate * t)
                    note[j] = 0.2 * math.sin(2 * math.pi * freq * vibrato * t)
                
                note = self.apply_envelope(note, attack=0.01, decay=0.05, sustain=0.5, release=0.1)
            else:
                # Rest (silence)
                note = np.zeros(int(self.sample_rate * note_duration))
            
            melody = np.concatenate([melody, note])
        
        return melody[:int(self.sample_rate * duration)]
    
    def generate_rhythm_guitar(self, duration):
        """Generate rhythm guitar chords"""
        # Chord progression (typical surf rock: E - A - B - A)
        chord_freqs = [
            164.81,  # E3
            220.00,  # A3
            246.94,  # B3
            220.00,  # A3
        ]
        
        chord_types = ['major', 'major', 'major', 'major']
        chord_duration = 2.0  # Each chord lasts 2 seconds
        
        rhythm = np.array([])
        num_chords = int(duration / chord_duration)
        
        for i in range(num_chords):
            chord_idx = i % len(chord_freqs)
            chord = self.generate_chord(
                chord_freqs[chord_idx], 
                chord_types[chord_idx], 
                chord_duration
            )
            rhythm = np.concatenate([rhythm, chord])
        
        return rhythm[:int(self.sample_rate * duration)]
    
    def generate_wave_ambience(self, duration):
        """Generate ocean wave sound effects"""
        ambience = np.array([])
        wave_cycle = 4.0  # Wave cycle duration
        num_cycles = int(duration / wave_cycle)
        
        for i in range(num_cycles):
            # Create white noise filtered to sound like waves
            noise = np.random.uniform(-0.1, 0.1, int(self.sample_rate * wave_cycle))
            
            # Apply wave envelope (swell and crash)
            envelope = np.zeros(len(noise))
            for j in range(len(noise)):
                t = j / len(noise)
                # Swell up then crash down
                envelope[j] = 0.5 * math.sin(math.pi * t) ** 2
            
            wave_sound = noise * envelope
            ambience = np.concatenate([ambience, wave_sound])
        
        return ambience[:int(self.sample_rate * duration)]
    
    def generate_drums(self, duration):
        """Generate simple drum pattern"""
        drums = np.zeros(int(self.sample_rate * duration))
        beat_duration = 0.5  # 120 BPM
        
        num_beats = int(duration / beat_duration)
        
        for i in range(num_beats):
            beat_start = int(i * beat_duration * self.sample_rate)
            
            # Kick drum (every beat)
            if i % 2 == 0:
                kick_freq = 60
                kick_duration = 0.1
                kick_samples = int(self.sample_rate * kick_duration)
                for j in range(kick_samples):
                    if beat_start + j < len(drums):
                        t = j / self.sample_rate
                        envelope = math.exp(-t * 20)
                        drums[beat_start + j] += 0.4 * envelope * math.sin(2 * math.pi * kick_freq * t)
            
            # Snare (every other beat)
            if i % 4 == 2:
                snare_duration = 0.05
                snare_samples = int(self.sample_rate * snare_duration)
                for j in range(snare_samples):
                    if beat_start + j < len(drums):
                        t = j / self.sample_rate
                        envelope = math.exp(-t * 30)
                        # Snare is noise-based
                        drums[beat_start + j] += 0.3 * envelope * random.uniform(-1, 1)
            
            # Hi-hat (every beat)
            hihat_duration = 0.02
            hihat_samples = int(self.sample_rate * hihat_duration)
            for j in range(hihat_samples):
                if beat_start + j < len(drums):
                    t = j / self.sample_rate
                    envelope = math.exp(-t * 50)
                    drums[beat_start + j] += 0.1 * envelope * random.uniform(-1, 1)
        
        return drums
    
    def mix_tracks(self, *tracks):
        """Mix multiple audio tracks together"""
        # Find the longest track
        max_length = max(len(track) for track in tracks)
        
        # Pad shorter tracks with zeros
        padded_tracks = []
        for track in tracks:
            if len(track) < max_length:
                padding = np.zeros(max_length - len(track))
                padded_track = np.concatenate([track, padding])
            else:
                padded_track = track
            padded_tracks.append(padded_track)
        
        # Mix all tracks
        mixed = np.sum(padded_tracks, axis=0)
        
        # Normalize to prevent clipping
        max_val = np.max(np.abs(mixed))
        if max_val > 0:
            mixed = mixed / max_val * 0.8  # Leave some headroom
        
        return mixed
    
    def save_wav(self, filename, audio_data):
        """Save audio data to WAV file"""
        # Convert to 16-bit PCM
        audio_data = np.clip(audio_data, -1.0, 1.0)
        audio_data = (audio_data * 32767).astype(np.int16)
        
        with wave.open(filename, 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(audio_data.tobytes())
        
        print(f"Saved: {filename}")
    
    def generate_full_track(self, filename="surf_music.wav"):
        """Generate complete surf music track"""
        print("Generating surf music...")
        print("Creating bass line...")
        bass = self.generate_bass_line(self.duration)
        
        print("Creating lead melody...")
        lead = self.generate_lead_melody(self.duration)
        
        print("Creating rhythm guitar...")
        rhythm = self.generate_rhythm_guitar(self.duration)
        
        print("Creating wave ambience...")
        waves = self.generate_wave_ambience(self.duration)
        
        print("Creating drum pattern...")
        drums = self.generate_drums(self.duration)
        
        print("Mixing tracks...")
        # Mix with different volume levels
        final_mix = self.mix_tracks(
            bass * 0.8,
            lead * 0.6,
            rhythm * 0.5,
            waves * 0.3,
            drums * 0.7
        )
        
        print("Saving to file...")
        self.save_wav(filename, final_mix)
        print(f"✅ Complete! Music saved as '{filename}'")
        print(f"Duration: {self.duration} seconds")

def main():
    """Generate multiple surf music tracks"""
    generator = SurfMusicGenerator(sample_rate=44100)
    
    # Generate main theme
    print("\n🎵 Generating Main Theme...")
    generator.duration = 120  # 2 minutes
    generator.generate_full_track("surf_main_theme.wav")
    
    # Generate menu music (shorter, calmer)
    print("\n🎵 Generating Menu Music...")
    generator.duration = 60  # 1 minute
    menu_bass = generator.generate_bass_line(60)
    menu_waves = generator.generate_wave_ambience(60)
    menu_lead = generator.generate_lead_melody(60) * 0.5  # Quieter
    menu_mix = generator.mix_tracks(menu_bass * 0.6, menu_waves * 0.5, menu_lead * 0.4)
    generator.save_wav("surf_menu_music.wav", menu_mix)
    
    print("\n✨ All music files generated successfully!")
    print("\nTo use in your game:")
    print("1. Place the .wav files in the same folder as your game")
    print("2. Update MusicManager to load these files:")
    print("   pygame.mixer.music.load('surf_main_theme.wav')")

if __name__ == "__main__":
    main()