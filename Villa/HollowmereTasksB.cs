// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// Neue Minispiele auf Hollowmere Manor, Gruppe B (11.12.2026): vier Sabotagen und vier Aufgaben auf den Atlas-Bausteinen
// AtlasManorB_*.cs, mit eigenem Halloween-Kleid fuer das Horrorfilm-Set in der Spukvilla. Apply schaltet sie ein
// (HollowmereTaskKit.Use prueft, ob Atlas die Art kennt) und traegt Bilder und Texte ein; kennt ein aelteres Atlas eine Art
// nicht, bleibt der bisherige Eintrag aus HollowmereMap.CustomTasks stehen (Reaktor und Funk dann wie bisher das Original).
//
//   Rekindle the Hearth (RestoreOxy)     hearth      gotischer Kamin: Scheite, Streichholz, Blasebalg (zwei Kamine)
//   Set Lights Down (FixLights)          darksearch  Sicherungskasten des Sets im Kerzenschein, verbrannte Sicherung tauschen
//   The Ritual Escalates (ResetReactor)  seals       Ektoplasma von den fuenf Siegeln des Beschwoerungskreises wischen
//   Radio Silence (FixComms)             tuner       Spinnweben vom Mast klopfen (Kraehe oben), dann die Crew im Rauschen suchen
//   Chart the Stars (ChartCourse)        dome        Herbsthimmel im Kuppelspalt: Jaeger, Sarg, Zwillinge
//   Focus the Telescope (Stabilize..)    scope       scharf stellen, dann den Geist im Fadenkreuz halten; selten fliegt eine Hexe vorbei
//   Sweep the Chimney (CleanO2Filter)    sweep       Schacht mit Vollmond oben; heraus fallen eine Fledermaus und eine Drehbuchseite
//   Open the Puzzle Box (Unlock..)       slidebox    Ebenholzkiste mit Runen der Karte, darin tanzt ein Skelett
//
// Bilder: Resources/villa/task_hm_<art>_<teil>.png, gleiche Masse und Anker wie die Teile des Bausteins; erzeugt mit
// tools/hm_tasks_b (Prompts, gen_all.sh fuer die Rohbilder in _rework/winter/roh/HB, bau_bilder.py schneidet, zeichnet und
// passt ein). Runen: die vorhandenen task_villa_rune*.png, Kerzenflamme = Kaminflamme.

using UnknownsAtlas;

namespace UnknownsHalloween;

internal static class HollowmereTasksB
{
    // Teile je Baustein (Dateiname im Baustein ohne "task_<art>_" und ".png"), Aufgabe und Name auf dieser Karte (null: bleibt)
    private static readonly (TaskTypes Task, string Kind, string Name, string[] Parts)[] Games =
    {
        (TaskTypes.RestoreOxy, "hearth", "Rekindle the Hearth",
            new[] { "fireplace", "grate", "log", "basket", "matchbox", "strip", "match", "bellows", "flame" }),
        (TaskTypes.FixLights, "darksearch", null, new[] { "box", "fuse", "fuse_sooty", "spare_tray", "plate", "lever", "candle" }),
        (TaskTypes.ResetReactor, "seals", null, new[] { "circle", "seal", "ice" }),
        (TaskTypes.FixComms, "tuner", null, new[] { "antenna", "ice", "radio", "knob" }),
        (TaskTypes.ChartCourse, "dome", null, new[] { "dome", "card" }),
        (TaskTypes.StabilizeSteering, "scope", null, new[] { "ring", "comet", "sleigh", "knob" }),
        (TaskTypes.CleanO2Filter, "sweep", null, new[] { "shaft", "soot", "brush", "ash", "boot", "wishlist" }),
        (TaskTypes.UnlockManifolds, "slidebox", null, new[] { "box", "lid", "bolt", "figure" }),
    };

    internal static void Apply(AtlasMapDef d)
    {
        foreach (var (task, kind, name, parts) in Games)
        {
            if (!HollowmereTaskKit.Use(d, task, kind, name)) continue;
            HollowmereTaskKit.Own(d, kind, parts);
            switch (kind)
            {
                case "darksearch":
                    // die Kerze teilt sich die Flamme mit dem Kamin
                    HollowmereTaskKit.Art(d, kind, ("task_darksearch_flame.png", "task_hm_hearth_flame.png"));
                    HollowmereTaskKit.Text(d, kind, ("FIND THE SOOTY FUSE", "FIND THE BURNT FUSE"), ("LIGHTS ON", "LIGHTS UP!"));
                    break;
                case "seals":
                    // Gravuren: die Runen der Karte (wie im Winterkleid)
                    for (int i = 0; i < 5; i++)
                        HollowmereTaskKit.Art(d, kind, ($"task_seals_rune{i}.png", $"task_villa_rune{i * 2 + 1}.png"));
                    HollowmereTaskKit.Text(d, kind, ("RUB OFF THE ICE", "WIPE OFF THE ECTOPLASM"),
                        ("KEEP THE SEALS FREE", "KEEP THE SEALS CLEAN"), ("#bits", "#8CF56AE6"));
                    break;
                case "tuner":
                    HollowmereTaskKit.Text(d, kind, ("KNOCK THE ICE OFF", "KNOCK THE WEBS OFF"), ("WE HEAR YOU", "THE CREW HEARS YOU"),
                        ("#bits", "#E6E2D6"), ("#crack", "#F0ECE2CC"));
                    break;
                case "dome":
                    // dieselben Sternbilder, Namen im Ton der Karte (der Wagen heisst in alter Ueberlieferung die Bahre)
                    HollowmereTaskKit.Text(d, kind, ("ORION", "THE HUNTER"), ("BIG DIPPER", "THE COFFIN"), ("GEMINI", "THE TWINS"));
                    break;
                case "scope":
                    HollowmereTaskKit.Text(d, kind, ("GOT IT!", "GOT THE SHOT!"));
                    break;
                case "slidebox":
                    for (int i = 0; i < 4; i++)
                        HollowmereTaskKit.Art(d, kind, ($"task_slidebox_rune{i}.png", $"task_villa_rune{i * 2}.png"));
                    break;
            }
        }
    }
}
