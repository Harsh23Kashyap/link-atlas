"""Authored examples; no participant or upstream trace data."""
import json
from pathlib import Path
SCENES = [
('night-library', [
'A library stays open after midnight for shift workers.',
'Install warm reading lights above shared wooden tables.',
'Let visitors borrow silent headphones at the entrance.',
'Create a quiet corner for nurses after their shifts.',
'Put a small coffee cart beside the book return.',
'Use a reusable cup deposit instead of disposable cups.',
'Turn returned books into a community recommendation wall.',
'Add a soundproof booth for practicing a job interview.',
'Make the night entrance accessible with a wide automatic door.',
'Connect the coffee cart to a late evening neighborhood walk.',
'Offer a shared table for people studying professional exams.',
'Combine the reading lights and headphone loans in a quiet zone.']),
('rain-garden', [
'Turn an unused parking lot into a neighborhood rain garden.',
'Collect roof runoff in shallow planted channels.',
'Use stepping stones so children can follow the water.',
'Plant native flowers that survive both floods and dry weeks.',
'Add a bench made from reclaimed timber.',
'Invite neighbors to paint the bench with local bird shapes.',
'Place a measuring pole beside the deepest rain basin.',
'Let a school class record water depth after storms.',
'Leave one gravel path accessible to wheelchairs.',
'Use the bird shapes as signs for different plant beds.',
'Put a rain gauge and observation notebook near the bench.',
'Connect the school observations to a seasonal garden map.']),
('repair-cafe', [
'Run a repair cafe for small household appliances.',
'Sort donated tools into clearly labeled trays.',
'Invite retired technicians to teach beginner volunteers.',
'Give each broken object a handwritten repair history.',
'Set up a swap shelf for working spare parts.',
'Use colored tags to separate electrical checks from cosmetic work.',
'Provide tea while people wait for a diagnosis.',
'Photograph each repair step for a public how-to board.',
'Have volunteers check appliance safety before returning it.',
'Turn the handwritten histories into a recurring problems guide.',
'Use the swap shelf to teach how common motors work.',
'Combine the how-to board and safety tags in a take-home checklist.']),
('museum-walk', [
'Create a museum tour guided by sounds instead of signs.',
'Record artists describing the texture of their materials.',
'Offer a short route for visitors with limited time.',
'Let children choose which sound leads to the next room.',
'Put tactile replicas beside fragile sculptures.',
'Use a small bell sound to mark the start of each story.',
'Invite visitors to record a memory inspired by one object.',
'Add a quiet route that avoids crowded interactive rooms.',
'Provide transcripts for every audio recording.',
'Pair visitor memories with the artists material descriptions.',
'Use the tactile replicas as stops on the short route.',
'Let visitors assemble a personal tour from sounds and transcripts.']),
('market-cart', [
'Design a mobile market cart for fresh vegetables.',
'Use removable crates to restock without closing the cart.',
'Offer recipe cards using whatever is cheapest that week.',
'Put a shaded folding seat beside the weighing scale.',
'Collect unsold vegetables for a community soup kitchen.',
'Use large printed prices visible from a wheelchair.',
'Add a pedal-powered cooler for leafy greens.',
'Let shoppers vote on next weeks produce with wooden tokens.',
'Build the frame from repairable bicycle parts.',
'Link the recipe cards to the soup kitchens weekly menu.',
'Place the voting tokens beside the removable crates.',
'Combine the cooler and shade canopy into a folding roof.']),
('story-game', [
'Make a cooperative story game about a lost lighthouse keeper.',
'Give each player a fragment of an old sea chart.',
'Let a storm erase one route at the end of each round.',
'Use memories of the keeper to unlock hidden paths.',
'Add a friendly bird that carries messages between islands.',
'Make fuel a shared resource for the lighthouse lamp.',
'Allow players to redraw one coast when they disagree.',
'Hide an alternative ending inside a song from the harbor.',
'Use the birds messages to reveal missing map fragments.',
'Let the lamp preserve one route against the storm.',
'Connect the harbor song to a memory of the keeper.',
'End with players drawing the coast they chose to protect.']),
('classroom-table', [
'Design a classroom table for collaborative science projects.',
'Add a washable whiteboard surface for rough diagrams.',
'Put shared tools in a removable center tray.',
'Use adjustable legs so students can sit or stand.',
'Install a small lamp that indicates when help is requested.',
'Give each team a folder for abandoned experiment ideas.',
'Let students attach cardboard dividers for quiet work.',
'Include a shallow spill tray for water experiments.',
'Use the whiteboard to label each tool in the center tray.',
'Put the abandoned ideas beside the help lamp for discussion.',
'Allow two tables to join for a larger experiment.',
'Combine adjustable legs and removable dividers for varied group sizes.']),
('train-station', [
'Redesign a small train station for travelers arriving at night.',
'Use a bright floor line to guide people to each platform.',
'Add sheltered seats with clear views of departure boards.',
'Provide a staffed help window near the main entrance.',
'Put a small play area where parents can still see the trains.',
'Let local shops deliver preordered food to a collection shelf.',
'Use tactile paving beside the bright guidance line.',
'Add a quiet waiting room away from loud announcements.',
'Provide text updates inside the quiet waiting room.',
'Place the food shelf beside the staffed help window.',
'Show the walking time to each platform on departure boards.',
'Connect sheltered seats and tactile guidance along one accessible route.'])]
PARAPHRASES=[
'Provide an entrance desk where visitors can pick up noise-isolating headsets.',
'Children could trace the flowing runoff by walking across flat stones.',
'Ask experienced retired repair workers to coach new helpers.',
'Give hurried visitors a compact version of the gallery journey.',
'Hand out cooking suggestions based on the weeks low-cost produce.',
'At each rounds end, have the storm wipe a path off the map.',
'Store communal equipment in a lift-out tray at the tables center.',
'Offer covered seating facing easy-to-read train departure displays.']
def build():
 episodes=[]
 for k,(name,texts) in enumerate(SCENES):
  for variant in ['base','exact-copy','paraphrase']:
   moves=list(texts)
   if variant=='exact-copy':moves[8]=moves[2]
   if variant=='paraphrase':moves[8]=PARAPHRASES[k]
   episodes.append({'id':f'E{k+1:02d}-{variant}','scene':name,'variant':variant,'moves':[{'id':f'M{i+1:02d}','text':x,'actor':i%2} for i,x in enumerate(moves)]})
 return {'provenance':'All texts authored for this diagnostic, not participant observations. Paraphrases are author-intended, not independently rated.','episodes':episodes}
if __name__=='__main__':Path('cohort.json').write_text(json.dumps(build(),indent=2)+'\n')
