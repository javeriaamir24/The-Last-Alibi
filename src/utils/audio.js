/**
 * Web Audio API ambient rain, distant thunder, and tactile investigation SFX manager.
 */

class NoirAudioManager {
  constructor() {
    this.ctx = null;
    this.isPlaying = false;
    this.sfxEnabled = true;
    this.masterGain = null;
    this.rainNode = null;
    this.thunderTimer = null;
    this.volume = 0.25;
  }

  initContext() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      this.ctx = new AudioCtx();
      this.masterGain = this.ctx.createGain();
      this.masterGain.gain.setValueAtTime(this.volume, this.ctx.currentTime);
      this.masterGain.connect(this.ctx.destination);
    }
    if (this.ctx && this.ctx.state === "suspended") {
      this.ctx.resume().catch(() => {});
    }
  }

  setVolume(val) {
    this.volume = Math.max(0, Math.min(1, val));
    if (this.ctx && this.masterGain) {
      this.masterGain.gain.setValueAtTime(this.volume, this.ctx.currentTime);
    }
  }

  setSfxEnabled(enabled) {
    this.sfxEnabled = Boolean(enabled);
    return this.sfxEnabled;
  }

  toggleSfx() {
    this.sfxEnabled = !this.sfxEnabled;
    if (this.sfxEnabled) this.playTap();
    return this.sfxEnabled;
  }

  toggle() {
    if (this.isPlaying) {
      this.stop();
      return false;
    }
    this.start();
    return true;
  }

  start() {
    this.initContext();
    if (!this.ctx || !this.masterGain || this.isPlaying) return;

    const bufferSize = this.ctx.sampleRate * 2;
    const noiseBuffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const output = noiseBuffer.getChannelData(0);
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;

    for (let i = 0; i < bufferSize; i++) {
      const white = Math.random() * 2 - 1;
      b0 = 0.99886 * b0 + white * 0.0555179;
      b1 = 0.99332 * b1 + white * 0.0750759;
      b2 = 0.96900 * b2 + white * 0.1538520;
      b3 = 0.86650 * b3 + white * 0.3104856;
      b4 = 0.55000 * b4 + white * 0.5329522;
      b5 = -0.7616 * b5 - white * 0.0168980;
      output[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.1;
      b6 = white * 0.115926;
    }

    const noise = this.ctx.createBufferSource();
    noise.buffer = noiseBuffer;
    noise.loop = true;

    const filter = this.ctx.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.setValueAtTime(760, this.ctx.currentTime);

    const rainGain = this.ctx.createGain();
    rainGain.gain.setValueAtTime(0.35, this.ctx.currentTime);

    noise.connect(filter);
    filter.connect(rainGain);
    rainGain.connect(this.masterGain);
    noise.start();

    this.rainNode = noise;
    this.isPlaying = true;
    this.scheduleThunder();
  }

  triggerThunder() {
    if (!this.ctx || !this.masterGain || !this.isPlaying) return;
    try {
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      const filter = this.ctx.createBiquadFilter();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(62, this.ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(28, this.ctx.currentTime + 3.2);
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(115, this.ctx.currentTime);
      gain.gain.setValueAtTime(0.001, this.ctx.currentTime);
      gain.gain.linearRampToValueAtTime(0.22, this.ctx.currentTime + 0.5);
      gain.gain.exponentialRampToValueAtTime(0.0001, this.ctx.currentTime + 3.6);
      osc.connect(filter);
      filter.connect(gain);
      gain.connect(this.masterGain);
      osc.start();
      osc.stop(this.ctx.currentTime + 4.0);
    } catch {
      // Ignore autoplay blocks
    }
    this.scheduleThunder();
  }

  scheduleThunder() {
    if (this.thunderTimer) window.clearTimeout(this.thunderTimer);
    const delay = Math.floor(Math.random() * 20000) + 15000;
    this.thunderTimer = window.setTimeout(() => {
      if (this.isPlaying) this.triggerThunder();
    }, delay);
  }

  playTone(freqs, durations, type = "sine", peak = 0.08) {
    if (!this.sfxEnabled) return;
    try {
      this.initContext();
      if (!this.ctx || !this.masterGain) return;
      let offset = 0;
      freqs.forEach((f, idx) => {
        const dur = durations[idx] || 0.22;
        const start = this.ctx.currentTime + offset;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.type = type;
        osc.frequency.setValueAtTime(f, start);
        gain.gain.setValueAtTime(0.0001, start);
        gain.gain.linearRampToValueAtTime(peak, start + 0.015);
        gain.gain.exponentialRampToValueAtTime(0.0001, start + dur);
        osc.connect(gain);
        gain.connect(this.masterGain);
        osc.start(start);
        osc.stop(start + dur + 0.02);
        offset += dur * 0.55;
      });
    } catch {
      // Safe fallback
    }
  }

  playTap() {
    this.playTone([420], [0.06], "triangle", 0.04);
  }

  playClueChime() {
    this.playTone([523.25, 659.25, 783.99], [0.16, 0.18, 0.28], "sine", 0.09);
  }

  playContradictionSting() {
    this.playTone([220, 207.65, 164.81], [0.14, 0.16, 0.34], "sawtooth", 0.06);
  }

  playAchievementChime() {
    this.playTone([440, 554.37, 659.25, 880], [0.12, 0.12, 0.14, 0.35], "triangle", 0.08);
  }

  stop() {
    if (this.rainNode) {
      try {
        this.rainNode.stop();
        this.rainNode.disconnect();
      } catch {
        // Ignore
      }
      this.rainNode = null;
    }
    if (this.thunderTimer) {
      window.clearTimeout(this.thunderTimer);
      this.thunderTimer = null;
    }
    this.isPlaying = false;
  }
}

export const noirAudio = new NoirAudioManager();
