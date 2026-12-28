# Connected services

An MCP connection lets Claude use another service with the user's own account. When one is connected and fits, use what it can do. When none is, the local way still makes a finished film. Looked up on 28 December 2026. Services change fast, so the tool list in the session always wins over this page.

## Five mandatory rules

1. **Discover automatically.** At the start of a job look at which connections and tools are there, what each can do and if it is signed in. Never assume.
2. **Choose intelligently** by intention, quality, task, speed and cost.
3. **Use full potential** of a connection that fits, and do not stay with FFmpeg, Python or Blender out of habit.
4. **Combine platforms.** One service makes the shots, another edits, the last checks and the export happen here.
5. **Fallback safely.** Something is missing or fails: another connection, then local tools. Paid work that was not agreed needs a yes. Never say that a service was used when it was not.

Two house rules stay: the voice is ElevenLabs or the user's own recording, also when another service offers voices. Nobody must sign up to use this repo, so always name the free way too.

## Is it worth it?

| The shot needs | First choice | Without a connection |
|---|---|---|
| The real product, app, logo or text | Local. AI changes labels and letters | The same |
| A place, person or event nobody filmed | A video model with reference pictures | Blender, free footage, drawn |
| A real person who speaks | Film them | Voice over pictures |
| The same product in many places | Picture model with references, then movement | Cut out and set into photos |
| A longer or repaired clip | Extension or edit model | Cut around it, slow it, still |
| Voice | ElevenLabs | User's recording or words on screen |
| Many small edits on a timeline that the user wants to go on with | An editor with a connection | `edit.py timeline` and files |

## Connection

| Capability | Do |
|---|---|
| MCP Server Discovery | Read the tools of the session. In Claude Code `/mcp` and `claude mcp list` |
| MCP Connection Detection | One harmless reading call, such as a list of models |
| MCP Authentication Management | The user signs in with `/mcp` or in the settings. Never ask for a password or key in the chat |
| Dynamic Tool Discovery | Tools may be loaded later: search by task, not by a name from memory |
| Tool Schema Inspection | Read inputs, limits and roles before the first call. Wrong inputs can cost credits |
| Provider Capability Registry | A short table in the project notes: service, what it can, limit, cost. Made new for each job |
| MCP Health Monitoring | If a reading call fails twice, treat it as away and tell the user |
| Dynamic Provider Selection | The table above, then the cheapest one that is good enough |
| Cross-Provider Tool Orchestration | Files in the project folder are the link between services, not their web addresses |
| MCP Error Recovery | Signed out: ask to sign in. Wrong input: correct. Busy: wait longer each time. Never send a paid job twice before looking at its state |
| Service busy or plan too small | Read the plan and ask for the price before promising a shot. Busy: try once more later, then take the free way and tell the user. A connected service is not always a usable one |

## Making pictures and video

| Capability | Use it when | Careful |
|---|---|---|
| Text-to-Video Generation | Mood, place, side shots | Little control. One action in each clip |
| Image-to-Video Generation | A picture is approved and shall move | The best way to keep the look |
| Video-to-Video Generation | The movement is right, the look is not | Faces change |
| Text-to-Image Generation | First pictures, style test | Cheap, so decide here and not in video |
| Image Editing and Restyling | One thing must change | Compare with the original |
| Reference-Based Video Generation | Person, product or place must stay | Clear pictures from several sides |
| Start/End Frame Generation | Exact join between two shots | Both pictures with the same light and size |
| One flying take that builds a photo | One strong photo and a short reel. Prompt and check: [photo-to-hero-shot](../../photo-to-hero-shot/SKILL.md) | Hidden cuts, an ending that is only similar |
| Multi-Shot Video Generation | Short scene, rough version | Cuts are the model's. Single shots give more control |
| Storyboard-to-Video Generation | Agreed stills | One still, one clip |
| AI Character Generation | A person who does not exist | Say that they are made |
| Character Consistency | One person, several shots | One sheet of pictures, same words, same clothes |
| Product Consistency | Real product | Put the real picture in afterwards when label or shape changes |
| Location Consistency | One place, several cameras | One wide picture as reference for all |
| Motion Transfer | A dance, a gesture | Rights for the moving person's video |
| Camera Motion Generation | Push, orbit, crane | One move in each clip, plain words |
| Video Extension | The clip ends too early | Look at the join frame by frame |
| Video Reframing | Wide into tall with new edges | For footage first `edit.py reframe` |
| Object Replacement | Wrong bottle, old sign | Not to deceive |
| Object Removal | Something disturbs | Look at shadows and mirrors |
| Video Restyling | Drawn look over footage | Flicker |
| AI Video Upscaling | Small source, large screen | Faces and letters get invented |
| Frame Enhancement | Soft or noisy pictures | Weak setting |
| Lip Sync | New language, new line | Only with the person's permission |
| AI Dubbing | Other languages | A native speaker checks. Tamil and Sinhala: see if the list has them |
| Talking Avatar Generation | Training, news in many languages | Label it. Never a real person without permission |
| AI Voice Generation | Voice | ElevenLabs only |
| AI Music Generation | Music of an exact length | Rights of the plan. No "like this artist" |
| AI Sound Effects | A sound nobody has | First the library in sound-and-assets |
| Background Removal | Person in front of graphics | Hair, hands |
| AI Video Restoration | Old family film, archive | Keep the original beside it. Do not invent faces |

## Editing through a service

| Capability | Do |
|---|---|
| Remote Timeline Editing | Read the timeline first, change a copy |
| Multitrack Editing | Fixed order: picture, graphics, words, voice, effects, music |
| Keyframe Editing | Few keys, look at the result |
| Motion Graphics Generation | Give brand colours and the real font. Ours are usually more exact |
| AI Color Grading | One shot first, then the rest like it |
| Audio Mixing | Voice first. Measure here with `check_film.py` |
| Automatic Caption Editing | Correct names and numbers by hand |
| B-Roll Generation | Real footage first, then free stock, then made |
| Reference-Based Editing | `look.py` numbers as the wish: length of shots, first cut, beat |
| Video Cutdown Generation | New start for each length, not only shorter |
| Timeline Version Control | New name before each large change, with one line why |
| Editable Project Export | Ask for the project or FCPXML, not only MP4 |
| Cross-Editor Project Handoff | `edit.py timeline`, media beside it, a test film to compare |

## Several services in one film

| Capability | Do |
|---|---|
| AI Model Comparison | The hardest shot, same picture and words, two models, smallest size |
| Best Model Selection | Judge face, hands, text, movement, light. Not the first pretty frame |
| Provider Cost Comparison | Cost for a second that can be used, with failed tries counted |
| Prompt Translation Between Models | Keep subject, action, camera, light, ending. Change only order, length and names of references |
| Automatic Provider Switching | After two bad results or an outage, inside the agreed limit |
| Multi-Model Generation Pipelines | Picture model, video model, upscaling. Check after each step |
| Multi-Provider Asset Composition | One grade and one grain over all at the end |
| Cross-Platform Asset Transfer | Download at once at full size. Links run out |
| Generation Job Monitoring | Keep the job number. Ask as often as the service says |
| Async Job Management | Start, do local work, collect |
| Automatic Retry and Recovery | One retry for a technical fault. Bad taste needs new words, not a retry |
| Asset Library Management | `shots/03/03-b-seedance.mp4`: shot, version, model |
| Generation History Management | `ledger.py add` for each result, also the failed |
| Output Quality Evaluation | Hands, eyes, letters, physics, first and last frame, flicker. 1 to 5 |
| Automated Generation Refinement | Change one thing at a time, three rounds at most, then another way |

## Cost, safety, rights

| Capability | Do |
|---|---|
| Credit Balance Checking | Read it before planning. Do not write it into public files |
| Generation Cost Estimation | Use the estimate of the service. If there is none, one smallest test |
| Credit Budget Management | Agree on a limit once: `ledger.py budget 200`. `ledger.py ask 45` before each job |
| Usage Limit Detection | Plan limits, length, size, jobs at the same time |
| Rate Limit Handling | Wait as told, then double the wait. No parallel storm |
| API Key and OAuth Security | Sign in in the browser. Keys only in the environment, never in chat, files or Git |
| Permission Management | Reading is free to do. Making, paying, publishing and deleting need a yes |
| Copyright and Usage Rights Tracking | Plan, date and terms in `--rights`. Ask if the film is an advert |
| Asset Provenance Tracking | `ledger.py` keeps service, model, words, references and a fingerprint of the file |
| Generation Audit Logs | `ledger.jsonl` in the project folder, not in public |

Client pictures, faces and unpublished products go to a service only when the user agrees to that.

## The platforms

None of these is needed. **Seen** means we looked at its tools in a session. **Read** means only its public pages.

**Higgsfield MCP.** Seen, reading only: we listed the models, we did not make anything. The list has text, picture and reference to video up to 4K, clips of 4 to 30 seconds with its default model, start and end picture, video edit and extension, motion transfer (Genjutsu), characters (Soul), adverts (Marketing Studio), background removal for video, lip sync, dubbing, music and sound effects. There are two connectors: a reading one that cannot make anything and the full one. If only `models_list` and `balance` are there, it is the reading one. [Page](https://higgsfield.ai/mcp), [help](https://higgsfield.ai/creator-hub/help-center/mcp-cli/how-do-i-connect-higgsfield-to-claude), address `https://mcp.higgsfield.ai/mcp`.

**InVideo MCP.** Read. A timeline editor for agents with colour, sound mix and making of pictures, video and sound. [Page](https://invideo.io/mcp/), [for agents](https://invideo.io/agents.md), address `https://mcp.invideo.io/mcp` on its page for agents on 28 December 2026. Other pages of theirs show `mcp-v2`, so read the page before connecting.

**Runway MCP.** Read. Pictures and video with the user's Runway plan. [Page](https://runwayml.com/mcp), [help](https://help.runwayml.com/hc/en-us/articles/51931843164691-Runway-MCP), address `https://mcp.runwayml.com/mcp`. Its developer server is another one and manages the account only.

**Luma MCP.** Read. Pictures with Uni-1, video with Ray 3.2 and other models of the plan. [Page](https://lumalabs.ai/mcp), [guide](https://lumalabs.ai/learning-center/articles/luma-claude-connector-guide). We did not find extension described for the official connector, so look at its tools.

**ElevenLabs MCP.** Seen, reading only in this check. Voices, speech, music, effects, pictures, video, lip sync. Each result costs credits, video asks for an estimate first. Our voice rules are in [sound-and-assets](../../sound-and-assets/SKILL.md).

Connect in Claude: Settings, Connectors, add. In Claude Code:

```bash
claude mcp add --transport http higgsfield https://mcp.higgsfield.ai/mcp
```

Then `/mcp` to sign in. The user does this, because it is their account.

## Example

"Make a ten second perfume advert." Higgsfield full connector is there, the limit is agreed. Three stills with a picture model, the user likes one. The bottle comes from the real photo. Two clips from stills with start and end picture, one in Blender for the exact label. Voice from ElevenLabs. Cut, grade, grain, sound and checks here. The ledger lists five jobs. In the answer: which shots were made by AI.
Without any connection: the same film in Blender, with free music and words on screen.
