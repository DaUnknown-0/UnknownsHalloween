// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// Neue Minispiele auf Hollowmere Manor, Gruppe D (11.12.2026): zwei Atlas-Bausteine mit eigenem Halloween-Kleid.
//   EmptyChute -> "chute" (AtlasWinterChute*.cs), "Clear the Prop Chute": oben im Kaminzimmer stecken Hexenbesen, Requisiten-
//     knochen und ein zusammengeklapptes Scheinwerferstativ verkeilt im Schacht; unten im Gewaechshaus kommen Knochen und
//     Kuerbisreste heraus, Knochen in die Requisitenkiste, Kuerbisreste in den Eimer.
//   MakeBurger -> "bake" (AtlasMechanicsBake.cs), "Bake Spooky Cookies": am Herd der Kueche Fledermaus, Kuerbis, Gespenst und
//     Knochen aus dem Teig stechen und backen (Catering fuer die Filmcrew).
// Apply schaltet die Bausteine ein (HollowmereTaskKit.Use prueft, ob Atlas die Art kennt) und traegt Bilder und Texte ein;
// kennt ein aelteres Atlas eine Art nicht, bleibt der bisherige Eintrag (EmptyChute: Minispiel des Spiels, MakeBurger:
// Airship-Original).
// Bilder: Resources/villa/task_hm_chute_*.png und task_hm_bake_*.png, gleiche Masse und Anker wie die Winterteile; erzeugt mit
// tools/hm_tasks_d (Prompts, gen_raw.sh fuer die Rohbilder in _rework/winter/roh/HD, make_images.py schneidet, zeichnet und
// passt ein). Die Tafel beider Bausteine ist das Tafelbild der Karte (task_villa_panel.png).

using UnknownsAtlas;

namespace UnknownsHalloween;

internal static class HollowmereTasksD
{
    private static readonly string[] ChuteParts = { "piece0", "piece1", "piece2", "hatch", "item0", "item1", "bin0", "bin1", "scene0" };

    private static readonly string[] BakeParts =
    {
        "board", "tray", "cutter", "raw", "done", "raw_1", "done_1", "raw_2", "done_2", "raw_3", "done_3",
    };

    internal static void Apply(AtlasMapDef d)
    {
        // Muellschacht des Sets: oben (Kaminzimmer) die verkeilten Requisiten ziehen, unten (Gewaechshaus) sortieren
        if (HollowmereTaskKit.Use(d, TaskTypes.EmptyChute, "chute", "Clear the Prop Chute"))
        {
            HollowmereTaskKit.Own(d, "chute", ChuteParts);
            // unten: der Wintergarten der Villa aus Gruppe C (Water the Plants liegt im selben Raum)
            HollowmereTaskKit.Art(d, "chute", ("task_chute_scene1.png", "task_hm_measure_scene.png"),
                ("task_museum_panel.png", "task_villa_panel.png"));
            HollowmereTaskKit.Text(d, "chute",
                ("PULL OUT THE TOP ONE FIRST", "PULL OUT THE TOP PROP FIRST"),
                ("STUCK! ANOTHER ONE LIES ON TOP", "STUCK! SOMETHING LIES ON TOP"),
                ("THE CHUTE IS CLEAR", "THE PROP CHUTE IS CLEAR"),
                ("ALL SORTED", "BONES AND PUMPKINS SORTED"));
        }

        // Kueche der Villa: Halloween-Kekse fuer das Catering ausstechen und backen
        if (HollowmereTaskKit.Use(d, TaskTypes.MakeBurger, "bake", "Bake Spooky Cookies"))
        {
            HollowmereTaskKit.Own(d, "bake", BakeParts);
            HollowmereTaskKit.Art(d, "bake", ("task_wald_panel.png", "task_villa_panel.png"));
            HollowmereTaskKit.Text(d, "bake", ("FRESH FROM THE OVEN", "TREATS FOR THE CREW"));
        }
    }
}
