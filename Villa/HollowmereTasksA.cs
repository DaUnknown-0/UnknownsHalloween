// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// Neue Minispiele auf Hollowmere Manor, Gruppe A (11.12.2026): acht Atlas-Bausteine (AtlasManorA_*.cs) mit eigenem
// Halloween-Kleid fuer das Horrorfilm-Set in der Spukvilla. Apply schaltet sie ein (HollowmereTaskKit.Use prueft, ob Atlas
// die Art kennt) und traegt Bilder und Texte ein; kennt ein aelteres Atlas eine Art nicht, bleibt der bisherige Eintrag aus
// HollowmereMap.CustomTasks stehen (UnlockSafe bleibt dann das Airship-Original).
// Bilder: Resources/villa/task_hm_<art>_<teil>.png, gleiche Masse und Anker wie die Teile des Bausteins; erzeugt mit
// tools/hm_tasks_a (Prompts, gen_all.sh fuer die Rohbilder in _rework/winter/roh/HA, bau_bilder.py schneidet, zeichnet und
// passt ein). Die Raumbilder der Stecktafel gibt es je Kartengroesse: Shields und UpperEngine liegen in der kleinen Villa in
// anderen Raeumen (Chapel, Laundry) als in der grossen (Family Crypt, Crew Camp).

using UnknownsAtlas;

namespace UnknownsHalloween;

internal static class HollowmereTasksA
{
    internal static void Apply(AtlasMapDef d)
    {
        // Tonmeister am Set: Schreie am Mikrofon aufnehmen, dann das Band in die Abspielmaschine einfaedeln
        if (HollowmereTaskKit.Use(d, TaskTypes.UploadData, "tapedeck", "Record the Screams"))
        {
            HollowmereTaskKit.Own(d, "tapedeck", "mic", "reel", "knob", "player", "roller", "lever", "note", "meter");
            HollowmereTaskKit.Text(d, "tapedeck", ("CAROLS RECORDED", "SCREAMS RECORDED"), ("PLAYING", "PLAYBACK!"));
        }

        // Set-Muell in den schwarzen Sack, zubinden, in den Abwurf an der Hauswand
        if (HollowmereTaskKit.Use(d, TaskTypes.EmptyGarbage, "sack", "Take Out the Trash"))
        {
            HollowmereTaskKit.Own(d, "sack", "open", "closed", "item0", "item1", "item2", "item3", "item4", "chute", "scene");
            HollowmereTaskKit.Text(d, "sack", ("PUT THE PAPER IN THE SACK", "PUT THE TRASH IN THE BAG"), ("SACK TIED", "BAG TIED"));
        }

        // Kuerbislichterkette am Treppengelaender: kaputte Birne finden und ersetzen
        if (HollowmereTaskKit.Use(d, TaskTypes.FixWiring, "bulbs", "Fix the Pumpkin Lights"))
        {
            HollowmereTaskKit.Own(d, "bulbs", "rail", "bulb", "dead", "cap", "box", "plug");
            HollowmereTaskKit.Text(d, "bulbs", ("MERRY AND BRIGHT", "SPOOKY AND BRIGHT"));
        }

        // Dispo in der Drehbuchmappe: Rabenfeder eintauchen, unterschreiben, abloeschen
        if (HollowmereTaskKit.Use(d, TaskTypes.SwipeCard, "signature", "Sign the Call Sheet"))
        {
            HollowmereTaskKit.Own(d, "signature", "book", "ink", "quill", "blotter");
            HollowmereTaskKit.Text(d, "signature", ("WELCOME, GUEST!", "CALL SHEET SIGNED"));
        }

        // Wandtresor hinter dem Ahnenportraet im Arbeitszimmer (bisher Airship-Original, steht nicht in CustomTasks)
        if (HollowmereTaskKit.Use(d, TaskTypes.UnlockSafe, "wallsafe", "Unlock the Safe"))
        {
            HollowmereTaskKit.Own(d, "wallsafe", "safe", "open", "painting", "lamp", "book", "bookopen", "note", "dial",
                "sym0", "sym1", "sym2", "sym3", "sym4", "sym5");
            HollowmereTaskKit.Text(d, "wallsafe", ("SLIDE THE PAINTING ASIDE", "SLIDE THE PORTRAIT ASIDE"));
        }

        // Lichtstellpult des Beleuchters: Kerzen (Key), Mondfenster (Fill), Hexenkessel (Back)
        if (HollowmereTaskKit.Use(d, TaskTypes.CalibrateDistributor, "moodlight", "Balance the Dimmer Board"))
        {
            HollowmereTaskKit.Own(d, "moodlight", "base", "key", "fill", "back");
            HollowmereTaskKit.Art(d, "moodlight", ("task_moodlight_knob.png", "task_hm_tapedeck_knob.png"));
            HollowmereTaskKit.Text(d, "moodlight", ("PERFECT LIGHT", "PERFECTLY SPOOKY"));
        }

        // alter Heizkessel im Keller: Messing, Kupferrohre, Spinnweben
        if (HollowmereTaskKit.Use(d, TaskTypes.ResetBreakers, "boilers", "Release the Boiler Pressure"))
            HollowmereTaskKit.Own(d, "boilers", "pipes", "gauge", "wheel", "steam");

        // Steckfeld des Set-Generators: Raumbilder passend zu den Raeumen dieser Kartengroesse
        if (HollowmereTaskKit.Use(d, TaskTypes.DivertPower, "patchboard", "Route Generator Power"))
        {
            HollowmereTaskKit.Own(d, "patchboard", "board", "jack", "plug", "card", "lever", "plate");
            bool small = d.Rooms == VillaSmall.Rooms;
            foreach (var s in new[] { "Weapons", "Shields", "LifeSupp", "Nav", "Security", "Comms", "UpperEngine", "LowerEngine" })
            {
                string own = small && (s == "Shields" || s == "UpperEngine") ? s + "_small" : s;
                HollowmereTaskKit.Art(d, "patchboard", ($"task_patchboard_icon_{s}.png", $"task_hm_patchboard_icon_{own}.png"));
            }
            // grosse Villa: Atlas verlegt die Ziele LifeSupp und UpperEngine in ihren echten Raum (Terrace = Balcony,
            // Graveyard = Laboratory); Bilder fuer den Fall, dass der Baustein diese Ziele einmal selbst anzeigt
            HollowmereTaskKit.Own(d, "patchboard", "icon_Balcony", "icon_Laboratory");
        }
    }
}
