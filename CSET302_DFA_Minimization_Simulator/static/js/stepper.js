/**
 * Reusable step playback controller shared across BFS, Table-Filling,
 * Partition Refinement, and Synchronized String Trace views.
 */
class StepPlayback {
  constructor({ totalSteps = 1, intervalMs = 1100, onStepChange, playButton }) {
    this.totalSteps = Math.max(1, totalSteps);
    this.intervalMs = intervalMs;
    this.onStepChange = onStepChange;
    this.playButton = playButton;
    this.index = 0;
    this.timer = null;
  }

  setSteps(totalSteps, startIndex = 0) {
    this.pause();
    this.totalSteps = Math.max(1, totalSteps);
    this.index = Math.min(Math.max(0, startIndex), this.totalSteps - 1);
    this.emit();
  }

  goTo(idx) {
    this.index = Math.min(Math.max(0, idx), this.totalSteps - 1);
    this.emit();
  }

  next() {
    if (this.index < this.totalSteps - 1) {
      this.index += 1;
      this.emit();
      return true;
    }
    this.pause();
    return false;
  }

  prev() {
    this.pause();
    if (this.index > 0) {
      this.index -= 1;
      this.emit();
    }
  }

  reset() {
    this.pause();
    this.index = 0;
    this.emit();
  }

  end() {
    this.pause();
    this.index = this.totalSteps - 1;
    this.emit();
  }

  togglePlay() {
    if (this.timer) {
      this.pause();
    } else {
      if (this.index >= this.totalSteps - 1) {
        this.index = 0;
        this.emit();
      }
      this.timer = window.setInterval(() => {
        if (!this.next()) {
          this.pause();
        }
      }, this.intervalMs);
      this.updatePlayLabel();
    }
  }

  pause() {
    if (this.timer) {
      window.clearInterval(this.timer);
      this.timer = null;
    }
    this.updatePlayLabel();
  }

  updatePlayLabel() {
    if (!this.playButton) return;
    const baseText = this.playButton.dataset.playText || "▶ Play";
    this.playButton.textContent = this.timer ? "⏸ Pause" : baseText;
  }

  emit() {
    if (this.onStepChange) {
      this.onStepChange(this.index, this.totalSteps);
    }
  }
}
