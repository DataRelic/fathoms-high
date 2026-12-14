// Capture each stereo render quantum in arrival order. Some audio devices
// report the same currentFrame for consecutive callbacks in the same batch.
class Pit extends AudioWorkletProcessor {
  process(inputs) {
    const channels = inputs[0];
    if (channels.length === 2) {
      this.cursor ??= currentFrame;
      this.port.postMessage([this.cursor, channels[0], channels[1]]);
      this.cursor += channels[0].length;
    }
    return true;
  }
}
registerProcessor('pit', Pit);
