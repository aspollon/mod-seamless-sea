-- CoA 2026-12-24: applied again after seamless_ships.sql now makes the hulls this file copies.
UPDATE `creature_template` SET `name` = 'Vrykul Ghostship' WHERE `entry` = 9610066;
UPDATE `spell_dbc` SET `Name_Lang_enUS` = 'Aimed Cannon', `Description_Lang_enUS` = 'Order an unmanned cannon to fire at your target.', `Speed` = 0, `SpellVisualID_1` = 0 WHERE `ID` = 963010;
UPDATE `spell_dbc` SET `SpellVisualID_1` = 963020 WHERE `ID` IN (963012, 963017, 963018, 963020);
DELETE FROM `spellvisual_dbc` WHERE `ID` = 963020;
INSERT INTO `spellvisual_dbc` (`ID`, `CastKit`, `ImpactKit`, `HasMissile`, `MissileModel`, `MissileDestinationAttachment`, `MissileAttachment`, `MissileMotion`) VALUES (963020, 13651, 13649, 1, 5073, 2, 20, 2644);
