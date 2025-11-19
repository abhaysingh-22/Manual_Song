const lyrics = `You're glowing
You colour and fracture the light
You can't help but shine
And I know that
You carry the world on your back
But look at you tonight
The lights, your face, your eyes
Exploding like fireworks in the sky
Sapphire
Touching on your body while you're pushing on me
Don't you end the party, I could do this all week
We'll be dancing till the morning, go to bed, we won't sleep
Cham-cham chamke sitare wargi (Sapphire)
Touching on your body while you're pushing on me
Don't you end the party, I could do this all week
We'll be dancin' till the morning, go to bed, we won't sleep
Cham-cham chamke sitare wargi
Look what we found, Karma reached out
Into our hearts and pulled us to our feet now
You know, the truth is we could disappear
Anywhere, as long as I got you there
When the sun dies, till the day shines
When I'm with you, there's not enough time
You are my spring flower, watching you bloom, wow
We are surrounded, but I can only see
The lights, your face, your eyes
Exploding like fireworks in the sky
Sapphire
Touching on your body while you're pushing on me
Don't you end the party, I could do this all week
We'll be dancin' till the morning, go to bed, we won't sleep
Cham-cham chamke sitare wargi (Sapphire)
Touching on your body while you're pushing on me
Don't you end the party, I could do this all week
We'll be dancin' till the morning, go to bed, we won't sleep
Cham-cham chamke sitare wargi (Sapphire)
Mahrooni do nain lubhaaye
Chaandni cham-cham chamkaaye (You're glowing)
Noor da mainu ghoont pilaaye
Jindadi ban jaaye
You're glowing (Ambraan di tu jhaalar paaye)
You colour and fracture the light (Badlan de Latha de suit banaaye)
Look at you tonight (Kirnaan nu rang-roop chadaye)
(Morni ban jaaye) Sapphire
Palkan uthaave te hanere ghatde
Unglaan'ch paake tu dhanak phirdi
Kivein Rabb ne do naina ute neelam jade?
Cham-cham chamke sitaare wargi (Sapphire)
Touching on your body while you're pushing on me
Don't you end the party, I could do this all week
We'll be dancing till the morning, go to bed, we won't sleep
Cham-cham chamke sitare wargi (Sapphire)
Touching on your body while you're pushing on me (The lights, your face, your eyes)
Don't you end the party, I could do this all week (Exploding)
We'll be dancing till the morning, go to bed, we won't sleep (Like fireworks in the sky)
Cham-cham chamke sitare wargi (Sapphire)
Touching on your body while you're pushing on me (The lights, your face, your eyes)
Don't you end the party, I could do this all week (Exploding)
We'll be dancing till the morning, go to bed, we won't sleep (Like fireworks in the sky)
Cham-cham chamke sitare wargi (Sapphire)
The lights, your face, your eyes
Exploding like fireworks in the sky
Sapphire`;

const delayMs = Number(process.argv[2]) || 900; // default 900ms between words

const words = lyrics.match(/\S+/g) || [];

async function printWords(tokens, delay) {
  for (let i = 0; i < tokens.length; i++) {
    process.stdout.write(tokens[i]);
    if (i < tokens.length - 1) process.stdout.write(' ');
    await new Promise(resolve => setTimeout(resolve, delay));
  }
  process.stdout.write('\n'); 
}

printWords(words, delayMs).catch(err => {
  console.error('Error:', err);
});
