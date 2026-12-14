function power(){
  if(!context)context=new AudioContext({sampleRate:48000});
  const awake=context.resume();
  if(!buffers){
    $('status').textContent='Loading the four recordings…';
    buffers=Promise.all(parts.map(async tape=>{
      const response=await fetch(tape.audio);
      if(!response.ok)throw Error('Recording unavailable');
      const b=await context.decodeAudioData(await response.arrayBuffer());
      if(Math.abs(b.duration-tape.seconds)>.002||b.numberOfChannels!==2)throw Error('Invalid recording');
      return b;
    })).then(all=>{
      $('status').textContent='';
      return all;
    }).catch(error=>{
      buffers=null;
      throw error;
    });
  }
  return Promise.all([awake,buffers]).then(([,a])=>a);
}
