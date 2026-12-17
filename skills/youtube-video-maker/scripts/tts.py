"""Text-to-speech adapter - YOU fill in `synth`.
Adaptateur de synthèse vocale - A VOUS de compléter `synth`.

The plugin does not ship with, or favour, any voice service. Write the body of
`synth(text, outfile)` for the service you use (a cloud API, a local engine, a
command-line tool...). Read any key from an environment variable: never write
a key in this file or in a repository.

Le plugin n'impose aucun service vocal. Écrivez le corps de `synth(text, outfile)`
pour le service que vous utilisez. Lisez les clés dans une variable
d'environnement : jamais dans ce fichier ni dans un dépôt.

Contract / contrat:
- `text`    : one sentence to speak / une phrase à dire
- `outfile` : path of the audio file to create (any format ffmpeg can read: wav, mp3...)
- raise an error if it fails / lever une erreur en cas d'échec

Example (a local command-line engine) / exemple (moteur local en ligne de commande):

    import subprocess
    def synth(text, outfile):
        subprocess.run(["my-tts", "--text", text, "--out", outfile], check=True)
"""


def synth(text, outfile):
    raise NotImplementedError(
        "Edit scripts/tts.py and implement synth(text, outfile) for your voice service. "
        "Modifiez scripts/tts.py et implémentez synth(text, outfile) pour votre service vocal."
    )
