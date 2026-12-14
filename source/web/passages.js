const reels=@@REELS@@;
async function loadPage(index){
  const page=pages[index],samples=(page.end-page.start)*spf;
  const [url,parts]=reels[index];
  const reply=await fetch(url);
  if(!reply.ok)throw Error('Recording unavailable for '+page.name);
  const data=await reply.arrayBuffer();
  return Promise.all(parts.map(async range=>{
    if(!range)return null;
    const sound=await context.decodeAudioData(data.slice(...range));
    if(sound.numberOfChannels!==2||sound.sampleRate!==sr||sound.length!==samples)
      throw Error('Incomplete recording for '+page.name);
    return sound;
  }));
}
