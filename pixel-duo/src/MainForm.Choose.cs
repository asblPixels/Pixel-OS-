using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using System.Windows.Forms;
using static Hop.Theme;

namespace Hop
{
    sealed partial class MainForm
    {
        // --- Choose -----------------------------------------------------------------------

        const int StuckWorthExplainingGB = 20;
        const int RoomRestartWaitSeconds = 60;

        static string WindowsLetter
        {
            get
            {
                string windows = Environment.GetFolderPath(Environment.SpecialFolder.Windows);
                return !string.IsNullOrEmpty(windows) ? windows.Substring(0, 1) : "C";
            }
        }

        string roomLetter;  // Make room has run on this drive, and its settings go back on when hop closes

        bool roomMade => roomLetter != null;

        bool RoomMadeHere => roomLetter != null && roomLetter == target.Letter;

        /// <summary>Linux's room on the chosen drive, less the download if that's going there too.</summary>
        int MaxLinuxGB => MaxLinuxGBOn(target);

        /// <summary>
        /// Free space after the drive, plus what the drive can give up. The download goes inside the drive, so it only
        /// costs what the drive could give up, never the free space after it. That's what the engine finds once the
        /// download is there, so the size chosen here is the size it plans for.
        /// </summary>
        int MaxLinuxGBOn(DriveChoice drive) => LinuxGBFrom(drive, 0);

        /// <summary>The same, with more the drive could give up once Make room or the shrink tool has freed it.</summary>
        int LinuxGBFrom(DriveChoice drive, int moreGB) =>
            drive.TailFreeGB + Math.Max(0, ShrinkableGB(drive) + moreGB - (DownloadGoesOn(drive) ? IsoDownloadGB : 0)) - ExpectedInstallerGB;

        static int ShrinkableGB(DriveChoice drive) => Math.Max(0, drive.UsableGB - drive.TailFreeGB);

        const long Gib = 1024L * 1024 * 1024;

        /// <summary>
        /// What Make room, the shrink tool and deleting restore points set aside after the drive: Linux, its installer and a
        /// little spare. The download isn't in it: it goes inside the drive, which keeps that much free instead.
        /// </summary>
        long RoomWantedBytes => (linuxGB + ExpectedInstallerGB + RoomSpareGB) * Gib;

        long RoomKeepFreeBytes => DownloadGoesOn(target) ? IsoDownloadGB * Gib : 0;

        bool DownloadGoesOn(DriveChoice drive)
        {
            var download = DownloadSpotFor(drive);
            return isoPath == null && (download != null ? download.Letter == drive.Letter : drive.IsWindows);
        }

        /// <summary>Stuck space under this isn't worth a restart, and Windows' own figures wander by about that much.</summary>
        const int RoomWorthGB = 5;

        /// <summary>
        /// More than the installer is expected to take, which Make room sets aside too: Omarchy's needs a second partition,
        /// and once hibernation is back on, Windows may not shrink the drive any further.
        /// </summary>
        const int RoomSpareGB = 4;

        int roomWantedGB;   // the Linux size Make room was for, which it comes back with

        /// <summary>Make room can still get Linux more of this drive than Windows releases now.</summary>
        bool RoomCanHelp => target.Blocker == null && !target.IsFreeSpace && !fullDisk && target.StuckGB >= RoomWorthGB && (!RoomTriedHere || MovingUnfinished);

        /// <summary>Windows' own Make room has run on this drive, now or before, and fell short: the shrink tool is what's left.</summary>
        bool RoomTriedHere => RoomMadeHere || (startup.ShrinkReady && startup.RoomTriedLetter != null && startup.RoomTriedLetter == target.Letter);

        /// <summary>
        /// Once Windows' own way has been tried here and it still keeps space back, hop's shrink tool can get it from outside
        /// Windows. Encryption is checked again, per drive, before anything changes.
        /// </summary>
        bool OfflineCanHelp => startup.ShrinkReady && target.Blocker == null && !target.IsFreeSpace && !fullDisk && target.StuckGB >= RoomWorthGB
            && !RoomCanHelp && RoomTriedHere && !(target.IsWindows && startup.BitLockerOn);

        /// <summary>The most Linux could have here: what Windows releases now, and with Make room, the stuck space too.</summary>
        int ReachLinuxGB => LinuxGBFrom(target, RoomCanHelp || OfflineCanHelp ? target.StuckGB : 0);

        /// <summary>What the engine will make. A download's real size isn't known until it's here.</summary>
        int ExpectedInstallerGB
        {
            get
            {
                if (isoPath == null) return InstallerGB;
                try { return Engine.InstallerGBFor(new FileInfo(isoPath).Length); }
                catch (Exception) { return InstallerGB; }
            }
        }

        DownloadDrive DownloadSpot => DownloadSpotFor(target);

        /// <summary>
        /// The Downloads folder as ever, unless it's short of room, or filling it would leave
        /// too little for Linux. Then whichever other drive has the most free.
        /// </summary>
        DownloadDrive DownloadSpotFor(DriveChoice drive)
        {
            var drives = startup.DownloadDrives;
            if (isoPath != null || drives == null || drives.Count == 0) return null;
            var picked = drives.FirstOrDefault(d => d.Letter == pickedDownload);
            if (picked != null) return picked;

            int room = IsoDownloadGB + 1;
            var usual = drives.FirstOrDefault(d => d.IsDefault);
            var other = drives.Where(d => d.Letter != drive.Letter && d.FreeGB >= room).OrderByDescending(d => d.FreeGB).FirstOrDefault();
            bool squeezes = usual != null && usual.Letter == drive.Letter && drive.TailFreeGB + Math.Max(0, ShrinkableGB(drive) - IsoDownloadGB) - InstallerGB < MinLinuxGB;
            if (usual != null && usual.FreeGB >= room && !(squeezes && other != null)) return usual;
            return other ?? usual;
        }

        /// <summary>What hop can fall back on if it can't list the drives: the same C: as ever.</summary>
        DriveChoice WindowsDrive => startup.Drives.FirstOrDefault(d => d.IsWindows) ?? startup.WindowsFallback;

        /// <summary>C: as ever, unless Make room is part way through elsewhere, or C: can't be used at all.</summary>
        async Task ChooseFirstTargetAsync()
        {
            target = startup.Drives.FirstOrDefault(d => !string.IsNullOrEmpty(startup.RoomLetter) && d.Letter == startup.RoomLetter) ?? WindowsDrive;
            if (target.Blocker != null)
                target = startup.Drives.FirstOrDefault(d => d.Blocker == null) ?? target;
            // Restart, Undo and Clean up don't need it, and it can take minutes. ShowChoose asks when it's needed.
            // A drive still being measured when hop opens is measured behind the screen, which can be used meanwhile.
            // Waiting for the shrink tool's restart doesn't need it either, and its buttons mustn't queue behind it.
            if (startup.Status == "none" && startup.ShrinkPhase != "waiting")
            {
                if (target.Estimated && target.Blocker == null) StartBackgroundMeasure();
                else await MeasureTargetAsync();
            }
        }

        Task backgroundMeasure;   // Windows working out how far a drive shrinks, while the screen can be used
        string backgroundId;      // which drive that is
        int chooseScreen = -1;    // the screen number ShowChoose last drew, so an answer only redraws that

        bool MeasuringHere => backgroundMeasure != null && !backgroundMeasure.IsCompleted && backgroundId == target?.Id;

        void StartBackgroundMeasure()
        {
            backgroundId = target.Id;
            measureError = null;
            backgroundMeasure = MeasureInBackgroundAsync(target.Id);
        }

        async Task MeasureInBackgroundAsync(string id)
        {
            await Task.Yield();
            bool stopped = false;
            try
            {
                var measured = await engine.GetDriveSpaceAsync(id);
                DriveChoice.Remember(startup.Drives, measured);
                if (target?.Id == id) { target = measured; measureError = null; }
            }
            // Stopped so another drive could be measured. Windows carries on with this one, for when it's chosen again.
            catch (System.Management.Automation.PipelineStoppedException) { stopped = true; }
            catch (Exception ex) { if (target?.Id == id) measureError = Describe(ex); }
            finally { if (backgroundId == id) backgroundId = null; }
            if (stopped) return;
            ShowMeasured(id);
        }

        /// <summary>
        /// Only the screen it was waiting for: anything since, such as a warning, stays as it is. With a list open it waits
        /// for that to close, so nothing moves under someone who is choosing.
        /// </summary>
        void ShowMeasured(string id)
        {
            var list = ListPicker.Open;
            if (list != null)
            {
                // After the choice itself, which draws the screen again and makes this one unnecessary.
                list.Closed += (s, e) => { if (IsHandleCreated && !IsDisposed) BeginInvoke((Action)(() => ShowMeasured(id))); };
                return;
            }
            if (target?.Id == id && screen == chooseScreen && !busy) ShowChoose();
        }

        /// <summary>One question at a time goes to the engine, so another drive's waits until this one stops.</summary>
        async Task StopBackgroundMeasureAsync()
        {
            if (backgroundMeasure == null || backgroundMeasure.IsCompleted) return;
            engine.StopIfRunning("Get-DriveSpace");
            try { await backgroundMeasure; } catch { }
        }

        string measureError;   // why Windows couldn't say how far the chosen drive shrinks

        /// <summary>
        /// Windows is only asked how far a drive really shrinks once it has been chosen, because that
        /// can take a while. Not knowing only stops installing there: it must not hide Undo.
        /// </summary>
        async Task MeasureTargetAsync()
        {
            measureError = null;
            if (!target.Estimated || target.Blocker != null) return;
            try
            {
                target = await engine.GetDriveSpaceAsync(target.Id);
                DriveChoice.Remember(startup.Drives, target);
            }
            catch (Exception ex) { measureError = Describe(ex); }
        }

        /// <summary>Reads the PC again and keeps the same drive chosen, if it's still there.</summary>
        async Task ReloadAsync()
        {
            // The work before this is done, so closing hop now is as safe as while it first reads the PC.
            reading = true;
            startup = await engine.GetStartupInfoAsync();
            target = startup.Drives.FirstOrDefault(d => d.Id == target?.Id) ?? WindowsDrive;
            await MeasureTargetAsync();
        }

        /// <summary>Another drive with room for Linux, for when this one hasn't any.</summary>
        DriveChoice BetterDrive => startup.Drives
            .Where(d => d.Id != target.Id && d.Blocker == null && MaxLinuxGBOn(d) >= MinLinuxGB && !SecondDiskStops(d))
            .OrderByDescending(d => d.UsableGB).FirstOrDefault();

        bool HasDriveChoice => FullDiskOffered || startup.Drives.Count > 1 || (isoPath == null && startup.DownloadDrives.Count(d => d.FreeGB > IsoDownloadGB) > 1);

        bool SecondDiskStops(DriveChoice drive) => selected != null && !drive.OnWindowsDisk
            && (selected.WindowsDiskOnly || (selected.SecondDiskOwnIsoOnly && isoPath == null));

        Run[] WhereLine(bool picker, Color brand)
        {
            if (!HasDriveChoice)
                return new[] { Run.Gray("à côté de Windows, avec"), Run.Black(linuxGB + " Go") };
            string size = linuxGB + " Go";
            return new[]
            {
                Run.Gray("sur"),
                new Run { Text = sentence.FitName(target.Kind == "disk" ? target.Title : target.InSentence, picker, "sur", "avec", size), Color = Ink, Picker = picker, Underline = brand },
                Run.Gray("avec"),
                Run.Black(size),
            };
        }

        void ShowChoose()
        {
            fullDisk = false;
            var system = Current;
            bool usable = target.Blocker == null;
            bool measuring = usable && target.Estimated && MeasuringHere;
            // Only an estimate so far, and nobody has asked Windows: nothing here is offered on a guess.
            if (usable && target.Estimated && measureError == null && !measuring)
            {
                _ = UseDriveAsync(target);
                return;
            }
            bool enoughSpace = usable && MaxLinuxGB >= MinLinuxGB;
            bool secureBootStops = selected != null && selected.SecureBootOff && startup.SecureBoot;
            bool secondDiskStops = usable && SecondDiskStops(target);
            bool unmeasured = usable && target.Estimated && measureError != null;
            bool refused = selected != null && selected.Refused != null;
            bool systemStops = refused || secureBootStops || secondDiskStops || unmeasured;
            // One size to pick, whether Windows releases it now or Make room has to get it first.
            bool roomCanHelp = usable && (RoomCanHelp || OfflineCanHelp);
            bool reachable = usable && ReachLinuxGB >= MinLinuxGB;
            linuxGB = reachable ? Math.Max(MinLinuxGB, Math.Min(ReachLinuxGB, linuxGB)) : MinLinuxGB;
            bool needRoom = roomCanHelp && linuxGB > MaxLinuxGB && !systemStops;

            // The drive has the room, but Windows can't release it. Deleting files wouldn't help.
            bool stuck = usable && !enoughSpace && !target.IsFreeSpace && LinuxGBFrom(target, target.StuckGB) >= MinLinuxGB;
            var better = enoughSpace ? null : BetterDrive;
            // What Make room was for, once it's done: all of it, or what Windows still keeps.
            int wanted = RoomMadeHere || AsideHere ? Math.Max(roomWantedGB, startup.RoomAsideWantedGB) : 0;
            bool otherDrive = startup.Drives.Any(d => d.Id != target.Id);

            string noteText;
            if (!usable)
                noteText = target.Blocker;
            else if (refused)
                noteText = selected.Refused;
            else if (secureBootStops)
                noteText = $"{system.Name} ne démarre pas avec Secure Boot activé.";
            else if (secondDiskStops)
                noteText = $"{system.Name} s'installe seulement sur le disque de Windows pour l'instant. Choisissez un lecteur de ce disque.";
            else if (unmeasured)
                noteText = $"Impossible de mesurer la place disponible sur {target.InSentence}. {measureError} {(otherDrive ? "Choisissez un autre disque ou rouvrez Pixel Duo." : "Rouvrez Pixel Duo.")}";
            else if (needRoom && MovingUnfinished && enoughSpace)
                noteText = $"Windows a libéré {MaxLinuxGB} Go pour l'instant, pas les {linuxGB} Go choisis. {StuckReason()}";
            else if (needRoom && !(!enoughSpace && better != null))
                noteText = RoomNeededNote();
            else if (stuck)
                noteText = StuckNote(better);
            else if (enoughSpace && wanted > MaxLinuxGB && linuxGB == MaxLinuxGB)
                noteText = $"Windows a libéré {MaxLinuxGB} Go, pas les {wanted} Go choisis. {StuckReason()}";
            else if (enoughSpace && AsideHere)
                noteText = $"{startup.RoomAsideGB} Go sont réservés pour Pixel OS. Rien d'autre ne change tant que vous n'avez pas cliqué sur Installer.";
            else if (!enoughSpace && better != null)
                noteText = $"{target.Title} n'a pas assez de place. {better.Title}, sur {better.DiskName}, a {(better.Estimated ? "environ " : "")}{better.UsableGB} Go disponibles.";
            else if (!enoughSpace && target.IsFreeSpace)
                noteText = $"Il manque environ {MinLinuxGB - MaxLinuxGB} Go dans cet espace libre. Choisissez un autre disque.";
            else if (!enoughSpace)
                noteText = $"Il manque environ {MinLinuxGB - MaxLinuxGB} Go libres sur ce disque. Supprimez des fichiers ou videz la corbeille, puis rouvrez Pixel Duo.{(target.IsWindows && startup.BitLockerOn ? " BitLocker est actif : gardez votre clé de récupération à portée de main." : "")}";
            else if (isoPath != null)
                noteText = $"Votre fichier : {Path.GetFileName(isoPath)}. Rien ne change sur votre disque tant que vous n'avez pas cliqué sur Installer.";
            else
            {
                var download = DownloadSpot;
                string saved = download != null && !download.IsDefault ? $" sur le disque {download.Letter}:" : "";
                noteText = $"{system.Name}{(system.Version != null ? " " + system.Version : "")} sera téléchargé depuis {system.Source}{saved}. Rien ne change sur votre disque tant que vous n'avez pas cliqué sur Installer.";
            }

            if (measuring)
            {
                // The estimate shows, and the systems and drives can be chosen. Nothing that changes the disk is offered until Windows answers.
                string letter = string.IsNullOrEmpty(target.Letter) ? "le disque" : $"disque {target.Letter}:";
                if (!(refused || secureBootStops || secondDiskStops))
                    noteText = $"Windows calcule encore la place disponible sur {target.InSentence}. Sur un grand disque, cela peut prendre quelques minutes.";
                ConfigureDrive(DriveMode.Edit, system);
                Arrange(new[]
                {
                    new[] { Run.Gray("Installer"), new Run { Text = system.Name, Color = Ink, Logo = LogoFor(selected), Picker = true, Underline = system.Color } },
                    WhereLine(true, Hairline),
                }, noteText, refused || secureBootStops || secondDiskStops ? Danger : Secondary, drive, 64);
                Footer(otherDrive ? "Choisir un autre disque" : null, otherDrive ? OpenDrivePicker : (Action)null, $"Mesure : {letter}…", null);
                chooseScreen = screen;
                return;
            }

            // Nothing has gone wrong yet if hop can still clear the way, so it doesn't read as an error.
            bool calm = (enoughSpace || needRoom || (stuck && (!RoomMadeHere || target.BlockerKind == "restore"))) && !systemStops;
            ConfigureDrive(stuck && !roomCanHelp ? DriveMode.Stuck : DriveMode.Edit, system);
            Arrange(new[]
            {
                new[] { Run.Gray("Installer"), new Run { Text = system.Name, Color = Ink, Logo = LogoFor(selected), Picker = true, Underline = system.Color } },
                WhereLine(true, Hairline),
            }, noteText, calm ? Secondary : Danger, usable ? drive : null, 64);

            Action install = enoughSpace && !needRoom && !systemStops ? () => _ = CheckThenConfirmAsync() : (Action)null;
            string primaryText = "Installer";
            Action primaryAction = install;
            if (secureBootStops && usable && !refused && !secondDiskStops)
            {
                primaryText = "Désactiver Secure Boot";
                primaryAction = () => _ = ShowTurnOffSecureBootAsync();
            }
            else if (better != null && !systemStops)
            {
                primaryText = $"Utiliser {better.InSentence}";
                primaryAction = () => _ = UseDriveAsync(better);
            }
            else if (needRoom && MovingUnfinished)
            {
                primaryText = "Déplacer encore";
                primaryAction = () => _ = MoveFilesAgainAsync();
            }
            else if (needRoom)
            {
                // The size chosen is past what Windows releases, so getting it is what comes next.
                primaryText = "Faire de la place";
                primaryAction = MakeRoomNext;
            }

            // The button is for the other drive then, so this link is the only way to Make room here.
            if (usable && !secondDiskStops && !unmeasured && needRoom && better != null)
                Footer("Faire de la place", MakeRoomNext, primaryText, primaryAction);
            else if (startup.OtherGB > 0)
                Footer($"Retirer {startup.OtherName} ({startup.OtherGB} Go)", ShowRemoveOther, primaryText, primaryAction);
            else if (!usable || secondDiskStops || unmeasured)
                Footer(otherDrive ? "Choisir un autre disque" : null, otherDrive ? OpenDrivePicker : (Action)null, primaryText, primaryAction);
            else if (stuck && RoomMadeHere && otherDrive && better == null)
                Footer("Choisir un autre disque", OpenDrivePicker, primaryText, primaryAction);
            else if (target.TailFreeGB > 0 && !target.IsFreeSpace)
                Footer($"Rendre les {target.TailFreeGB} Go libres à {(target.IsWindows ? "Windows" : target.Title)}", () => _ = ExpandWindowsAsync(), primaryText, primaryAction);
            else if ((stuck || target.StuckGB >= StuckWorthExplainingGB) && target.BlockerKind == "restore")
                Footer("Supprimer les points de restauration", ShowDeleteRestorePoints, primaryText, primaryAction);
            else
                Footer("Windows et vos fichiers restent.", null, primaryText, primaryAction);
            OfferLeftovers();
            chooseScreen = screen;
        }

        bool roomFailed;   // Make room restarted, then couldn't finish, and its settings have gone back

        bool MovingUnfinished => RoomMadeHere && engine.RoomUnfinished;

        Task MoveFilesAgainAsync() => WorkThenChooseAsync(new[] { new[] { Run.Black("Déplacement"), Run.Gray("des fichiers gênants") } },
            async () => { if (!await engine.CompleteMakeRoomAsync()) { roomFailed = true; roomLetter = null; } }, ex => ShowCouldntMakeRoom(ex));

        /// <summary>Make room has set space aside after the chosen drive, which an install there takes.</summary>
        bool AsideHere => startup.RoomAsideGB > 0 && startup.RoomAsideLetter == target.Letter && target.TailFreeGB > 0;

        /// <summary>Windows' own way first. Once that's been, hop's shrink tool.</summary>
        void MakeRoomNext()
        {
            if (RoomCanHelp) _ = ShowMakeRoomAsync();
            else _ = ShowShrinkOfflineAsync();
        }

        string RoomNeededNote()
        {
            if (!RoomCanHelp)
                return $"Windows ne peut libérer que {Math.Max(0, MaxLinuxGB)} Go, à cause de fichiers qu'il ne peut pas déplacer. Pour {linuxGB} Go, Pixel Duo peut réduire {target.InSentence} hors de Windows, avec un redémarrage.";
            string now = MaxLinuxGB >= MinLinuxGB ? $"Windows peut libérer {MaxLinuxGB} Go tout de suite." : "Windows ne peut pas encore libérer assez de place.";
            string how = target.IsWindows ? "avec un redémarrage" : "ce qui peut prendre 15 minutes ou plus";
            return $"{now} Pour {linuxGB} Go, il faut d'abord déplacer ce qui gêne, {how}. Vos fichiers ne sont pas touchés.";
        }

        /// <summary>What still stops Windows releasing more, once Make room has been, in plain words.</summary>
        string StuckReason()
        {
            if (MovingUnfinished) return "Windows s'est arrêté avant la fin. Recommencer peut libérer plus de place.";
            if (target.BlockerKind == "restore") return $"Des points de restauration gênent sur {target.InSentence}.";
            if (target.BlockerKind == "file" && target.ShrinkBlocker != null)
                return $"Impossible de déplacer {target.Letter}:{target.ShrinkBlocker}, en fin de disque. Si un jeu ou un logiciel l'utilise, fermez-le et réessayez.";
            if (target.BlockerKind == "ntfs") return "Des données internes de Windows, en fin de disque, gênent et ne peuvent pas être déplacées.";
            return target.ShrinkBlocker != null ? $"{target.ShrinkBlocker} gêne." : "Un fichier que Windows ne peut pas déplacer gêne.";
        }

        string StuckNote(DriveChoice better)
        {
            int release = Math.Max(0, target.UsableGB);
            if (roomFailed)
                return "Le déplacement n'a pas marché après le redémarrage. Vos réglages sont remis comme avant. Vous pouvez réessayer.";
            if (MovingUnfinished)
                return $"Windows s'est arrêté avant la fin : {release} Go sont utilisables pour l'instant. Recommencer peut en libérer plus.";
            if (!RoomMadeHere)
                return better == null
                    ? $"{target.Title} a de la place, mais Windows ne peut pas encore la libérer. Pixel Duo peut essayer de déplacer ce qui gêne."
                    : $"{target.Title} a de la place, mais Windows ne peut pas encore la libérer. Faites de la place, ou utilisez {better.InSentence} : {(better.Estimated ? "environ " : "")}{better.UsableGB} Go disponibles.";
            if (target.BlockerKind == "restore")
                return $"{release} Go sont utilisables. Des points de restauration sur {target.InSentence} empêchent d'en libérer plus.";
            if (target.BlockerKind == "file" && target.ShrinkBlocker != null)
                return $"{release} Go sont utilisables. {target.Letter}:{target.ShrinkBlocker} bloque la suite. Si un jeu ou un logiciel l'utilise, fermez-le, puis recommencez.";
            string blocker = target.BlockerKind == "ntfs" ? "Une donnée interne de Windows" : target.ShrinkBlocker ?? "Un élément du disque";
            string bitLocker = target.IsWindows && startup.BitLockerOn ? " BitLocker est actif sur ce disque." : "";
            string instead = MaxLinuxGB >= MinLinuxGB ? "" : startup.Drives.Any(d => d.Id != target.Id) ? " Choisissez un autre disque." : " Windows ne peut pas réduire davantage ce disque.";
            return $"Pixel Duo a fait toute la place possible : {release} Go. {blocker} limite le reste.{instead}{bitLocker}";
        }

        // --- Choosing a drive -------------------------------------------------------------

        void OpenDrivePicker()
        {
            if (busy) return;
            var rows = startup.Drives;
            if (rows.Count == 0) return;
            var items = rows.Select(d => new PickerItem
            {
                Name = d.Title,
                Note = d.Blocker != null ? (d.Kind == "disk" ? "Inutilisable" : $"{d.DiskName} · inutilisable")
                    : $"{d.DiskName} · {(d.Estimated ? "environ " : "")}{d.UsableGB} Go disponibles",
                Dimmed = d.Blocker != null,
            }).ToList();
            // After every drive, and never chosen by itself: it's on a screen of its own from here.
            if (FullDiskOffered) items.Add(new PickerItem { Name = "Replace Windows", Note = "Erases the whole disk" });
            var downloads = isoPath == null ? startup.DownloadDrives.Where(d => d.FreeGB > IsoDownloadGB).ToList() : new List<DownloadDrive>();
            var spot = DownloadSpot;
            string footer = downloads.Count > 1 && spot != null ? $"Télécharger sur le disque {spot.Letter}:…" : null;
            var picker = new ListPicker(items, rows.FindIndex(d => d.Id == target.Id), footer, 460);
            picker.Picked += i =>
            {
                if (i < rows.Count) _ = UseDriveAsync(rows[i]);
                else _ = ReplaceWindowsAsync();
            };
            picker.FooterClicked += () => OpenDownloadPicker(downloads);
            var anchor = sentence.PickerScreenBounds(1);
            picker.Show(new Point(anchor.Left - S(13), anchor.Bottom + S(8)));
        }

        void OpenDownloadPicker(List<DownloadDrive> downloads)
        {
            var items = downloads.Select(d => new PickerItem
            {
                Name = $"Disque {d.Letter}:",
                Note = (d.IsDefault ? "Votre dossier Téléchargements · " : "") + $"{d.FreeGB} Go libres",
            }).ToList();
            var picker = new ListPicker(items, downloads.FindIndex(d => d.Letter == DownloadSpot?.Letter), null, 400);
            picker.Picked += i =>
            {
                pickedDownload = downloads[i].Letter;
                ShowChoose();
            };
            var anchor = sentence.PickerScreenBounds(1);
            picker.Show(new Point(anchor.Left - S(13), anchor.Bottom + S(8)));
        }

        async Task UseDriveAsync(DriveChoice choice)
        {
            // The drive being measured behind the screen is still being measured: back to it, without asking again.
            bool beingMeasured = backgroundMeasure != null && !backgroundMeasure.IsCompleted && backgroundId == choice.Id;
            if (choice.Blocker != null || !choice.Estimated || beingMeasured)
            {
                target = choice;
                ShowChoose();
                return;
            }
            await StopBackgroundMeasureAsync();
            BeginReading(new[] { new[] { Run.Gray("Mesure :"), Run.Black(choice.InSentence) } }, "Windows calcule la place disponible. Cela peut prendre une minute.");
            try
            {
                var measured = await engine.GetDriveSpaceAsync(choice.Id);
                measureError = null;
                target = measured;
                DriveChoice.Remember(startup.Drives, target);
                EndWork();
                ShowChoose();
            }
            catch (Exception ex)
            {
                EndWork();
                // Back then says why on the drive itself, and doesn't ask again by itself.
                if (choice.Id == target.Id) measureError = Describe(ex);
                Arrange(new[] { new[] { Run.Gray("Mesure impossible :"), Run.Black(choice.InSentence) } }, Describe(ex), Danger, null, 0);
                Footer("Retour", ShowChoose, null, null);
            }
        }

        async Task ShowTurnOffSecureBootAsync()
        {
            int held = HoldScreen();
            InstallSteps plan;
            try
            {
                await StopBackgroundMeasureAsync();
                plan = await engine.GetSecureBootStepsAsync();
            }
            catch (Exception ex)
            {
                if (ReleaseScreen(held)) ShowBlocked(Describe(ex));
                return;
            }
            if (!ReleaseScreen(held)) return;

            steps.Set(plan.Steps, plan.Notes.Skip(1).ToArray());
            Arrange(new[] { new[] { Run.Gray("Désactiver"), Run.Black("Secure Boot") } },
                "C'est un réglage du BIOS, que Pixel Duo ne peut pas changer. Windows et vos fichiers ne sont pas touchés.", Secondary, steps, 24);
            Footer(plan.Notes.FirstOrDefault(), null, "Redémarrer vers le BIOS", () => _ = RestartToBiosAsync(), "Retour", ShowChoose);
        }

        async Task ShowMakeRoomAsync()
        {
            int held = HoldScreen();
            InstallSteps plan;
            try
            {
                await StopBackgroundMeasureAsync();
                plan = await engine.GetMakeRoomStepsAsync(target.Letter, target.BlockerKind);
            }
            catch (Exception ex)
            {
                if (ReleaseScreen(held)) ShowBlocked(Describe(ex));
                return;
            }
            if (!ReleaseScreen(held)) return;

            string title = target.InSentence;
            ConfigureDrive(DriveMode.Stuck, Current);
            steps.Set(plan.Steps, plan.Notes.Skip(1).ToArray());
            Arrange(new[] { new[] { Run.Gray("Faire de la place :"), Run.Black($"{linuxGB} Go") } },
                $"La place existe sur {title}, mais des fichiers empêchent Windows de la libérer. Pixel Duo les déplace, puis réserve {linuxGB} Go.", Secondary, drive, 24);
            PlaceSteps(drive.Bottom + S(24));
            steps.Visible = true;
            Footer(plan.Notes.FirstOrDefault(), null, plan.Restart ? "Continuer et redémarrer" : "Faire de la place", () => _ = MakeRoomAsync(), "Retour", ShowChoose);
        }

        async Task MakeRoomAsync()
        {
            BeginWork(new[] { new[] { Run.Gray("On fait"), Run.Black("de la place") } }, "Démarrage…");
            roomFailed = false;
            roomLetter = null;   // the engine puts back any earlier run before it starts
            try
            {
                // The restart is on its way, and Windows closes hop. Only another drive gets past this.
                roomWantedGB = linuxGB;
                if (await engine.StartMakeRoomAsync(target.Letter, linuxGB, RoomWantedBytes, RoomKeepFreeBytes, target.BlockerKind))
                {
                    await WaitForRoomRestartAsync();
                    return;
                }
                roomLetter = target.Letter;
            }
            catch (Exception ex)
            {
                EndWork();
                ShowCouldntMakeRoom(ex);
                return;
            }
            await ReloadThenChooseAsync();
        }

        /// <summary>The work is done, so not being able to read the PC again afterwards isn't the work failing.</summary>
        async Task ReloadThenChooseAsync()
        {
            try { await ReloadAsync(); }
            catch (Exception ex)
            {
                EndWork();
                ShowBlocked("C'est fait, mais ce PC n'a pas pu être relu ensuite. Rouvrez Pixel Duo. " + Describe(ex));
                return;
            }
            EndWork();
            ShowChoose();
        }

        /// <summary>Windows closes hop as it restarts. If that's cancelled, hop mustn't say "Restarting" for good.</summary>
        async Task WaitForRoomRestartAsync()
        {
            await Task.Delay(RoomRestartWaitSeconds * 1000);
            EndWork();
            ShowRoomRestartStopped(null);
        }

        void ShowRoomRestartStopped(string problem)
        {
            roomLetter = target.Letter;   // so closing hop now puts its settings back
            Arrange(new[] { new[] { Run.Gray("Ce PC"), Run.Black("n'a pas redémarré.") } },
                problem ?? "Quelque chose a empêché le redémarrage. Enregistrez votre travail et redémarrez, ou revenez en arrière : les réglages seront remis comme avant.",
                problem == null ? Secondary : Danger, null, 0);
            Footer("Retour", () => _ = CancelRoomRestartAsync(), "Redémarrer", () => _ = RetryRoomRestartAsync());
        }

        async Task RetryRoomRestartAsync()
        {
            BeginWork(new[] { new[] { Run.Gray("On fait"), Run.Black("de la place") } }, "Démarrage…");
            try
            {
                await engine.RestartForRoomAsync();
                await WaitForRoomRestartAsync();
            }
            catch (Exception ex)
            {
                EndWork();
                ShowRoomRestartStopped(Describe(ex));
            }
        }

        Task CancelRoomRestartAsync() => WorkThenChooseAsync(new[] { new[] { Run.Gray("Remise en place"), Run.Black("des réglages") } },
            async () =>
            {
                await engine.RestoreRoomSettingsAsync();
                roomLetter = null;
            },
            ex => ShowRoomRestartStopped(Describe(ex)));

        // --- Shrinking from outside Windows ---------------------------------------------

        // The same as Make room's: the download stays inside the drive, so it isn't shrunk away as well.
        long ShrinkWantedBytes => RoomWantedBytes;
        long ShrinkKeepFreeBytes => RoomKeepFreeBytes;

        async Task ShowShrinkOfflineAsync()
        {
            int held = HoldScreen();
            InstallSteps plan;
            try
            {
                await StopBackgroundMeasureAsync();
                plan = await engine.GetOfflineShrinkStepsAsync(target.Letter, ShrinkWantedBytes, ShrinkKeepFreeBytes);
            }
            catch (Exception ex)
            {
                if (ReleaseScreen(held)) ShowCouldntMakeRoom(ex);
                return;
            }
            if (!ReleaseScreen(held)) return;

            ConfigureDrive(DriveMode.Stuck, Current);
            steps.Set(plan.Steps, plan.Notes.Skip(1).ToArray());
            Arrange(new[] { new[] { Run.Gray("Faire de la place :"), Run.Black($"{linuxGB} Go") } },
                $"Windows ne peut pas déplacer certains de ses fichiers pendant qu'il tourne. L'outil de réduction peut réduire {target.InSentence} hors de Windows.", Secondary, drive, 24);
            PlaceSteps(drive.Bottom + S(24));
            steps.Visible = true;
            Footer(plan.Notes.FirstOrDefault(), null, "Réduire et redémarrer", () => _ = ShrinkOfflineAsync(), "Retour", ShowChoose);
        }

        async Task ShrinkOfflineAsync()
        {
            BeginWork(new[] { new[] { Run.Gray("On fait"), Run.Black("de la place") } }, "Démarrage…");
            try
            {
                roomWantedGB = linuxGB;
                await engine.StartOfflineShrinkAsync(target.Letter, linuxGB, ShrinkWantedBytes, ShrinkKeepFreeBytes);
                await Task.Delay(RoomRestartWaitSeconds * 1000);
                EndWork();
                ShowShrinkWaiting(null);
            }
            catch (Exception ex)
            {
                EndWork();
                ShowCouldntMakeRoom(ex);
            }
        }

        /// <summary>The shrink tool is set up, but the PC hasn't restarted into it.</summary>
        void ShowShrinkWaiting(string problem)
        {
            Arrange(new[] { new[] { Run.Gray("Ce PC"), Run.Black("n'a pas redémarré.") } },
                problem ?? "L'outil de réduction est prêt pour le prochain redémarrage. Enregistrez votre travail et redémarrez, ou annulez : rien ne changera.",
                problem == null ? Secondary : Danger, null, 0);
            Footer("Ne pas réduire", () => _ = StopShrinkAsync(), "Redémarrer", () => _ = RestartIntoShrinkAsync());
        }

        async Task RestartIntoShrinkAsync()
        {
            BeginWork(new[] { new[] { Run.Gray("On fait"), Run.Black("de la place") } }, "Redémarrage…");
            try
            {
                await StopBackgroundMeasureAsync();
                await engine.RestartIntoShrinkAsync();
                await Task.Delay(RoomRestartWaitSeconds * 1000);
                EndWork();
                ShowShrinkWaiting(null);
            }
            catch (Exception ex)
            {
                EndWork();
                ShowShrinkWaiting(Describe(ex));
            }
        }

        Task StopShrinkAsync() => WorkThenChooseAsync(new[] { new[] { Run.Gray("Annulation"), Run.Black("de la réduction") } },
            async () => { await StopBackgroundMeasureAsync(); await engine.StopOfflineShrinkAsync(); }, ex => ShowShrinkWaiting(Describe(ex)));

        /// <summary>Changes something on the PC, reads it again and goes back to choosing.</summary>
        async Task WorkThenChooseAsync(Run[][] lines, Func<Task> work, Action<Exception> failed)
        {
            BeginWork(lines, "Démarrage…");
            try { await work(); }
            catch (Exception ex)
            {
                EndWork();
                failed(ex);
                return;
            }
            await ReloadThenChooseAsync();
        }

        void ShowCouldntMakeRoom(Exception ex)
        {
            Arrange(new[] { new[] { Run.Gray("Impossible de"), Run.Black("faire de la place") } }, Describe(ex), Danger, null, 0);
            Footer("Retour", ShowChoose, null, null);
        }

        void ShowDeleteRestorePoints()
        {
            Arrange(new[] { new[] { Run.Gray("Supprimer"), Run.Black("les points de restauration ?") } },
                $"Ils empêchent de libérer de la place. Ceux du disque {target.Letter}: seront supprimés définitivement. Vos fichiers ne sont pas touchés, et Windows en recréera plus tard.",
                Secondary, null, 0);
            Footer("Retour", ShowChoose, "Supprimer", () => _ = DeleteRestorePointsAsync());
        }

        Task DeleteRestorePointsAsync() => WorkThenChooseAsync(new[] { new[] { Run.Gray("On fait"), Run.Black("de la place") } },
            async () =>
            {
                await StopBackgroundMeasureAsync();
                roomWantedGB = linuxGB;
                await engine.ClearRestorePointsAsync(target.Letter, linuxGB, RoomWantedBytes, RoomKeepFreeBytes);
            }, ShowCouldntMakeRoom);

        void ConfigureDrive(DriveMode mode, Distro system)
        {
            drive.Mode = mode;
            drive.FitToMode();
            drive.InstallerGB = ExpectedInstallerGB;
            drive.ReleaseGB = Math.Max(0, target.UsableGB);
            drive.StuckFile = FileNameOf(target.ShrinkBlocker);
            drive.DiskName = target.DiskName ?? "";
            drive.DriveTitle = target.Title;
            drive.DriveLabel = target.IsWindows ? "Windows" : target.Title;
            drive.IsFreeSpace = target.IsFreeSpace;
            drive.WindowsGB = target.IsFreeSpace ? 0 : Math.Max(1, target.SizeGB);
            drive.TailFreeGB = target.TailFreeGB;
            drive.UsedGB = target.UsedGB;
            drive.SystemName = system.Name;
            drive.Brand = system.Color;
            // Replacing Windows only makes the installer. Windows stays until the Linux installer erases it.
            drive.Legend = fullDisk ? $"Installer · about {InstallerGB} GB. Windows stays until the Linux installer erases it" : null;
            drive.MinLinuxGB = fullDisk ? 0 : MinLinuxGB;
            bool striped = mode == DriveMode.Edit && (RoomCanHelp || OfflineCanHelp);
            drive.MaxLinuxGB = Math.Max(drive.MinLinuxGB, striped ? ReachLinuxGB : MaxLinuxGB);
            drive.ReleasableGB = striped ? MaxLinuxGB : int.MaxValue;
            drive.LinuxGB = fullDisk ? 0 : linuxGB;
            drive.Invalidate();
        }

        /// <summary>Said in the list, before it's chosen, when this PC would need Secure Boot off for it.</summary>
        string PickerNote(Distro d) =>
            d.Refused != null ? (d.FullDisk ? "Only to replace Windows" : "Not offered yet")
            // In place of its note, not after it: both together left no room for the name, as "Cachy…" in a real Windows 11.
            : d.SecureBootOff && startup.SecureBoot ? "Needs Secure Boot off" : d.Note;

        /// <summary>Windows names it by its whole path, which can be too long for the header.</summary>
        static string FileNameOf(string path) => string.IsNullOrEmpty(path) ? null : path.Substring(path.LastIndexOf('\\') + 1);

        void OpenPicker()
        {
            if (busy || catalog == null) return;
            // What can't be installed here reads quieter, and choosing it still says why.
            var items = catalog.Select(d => new PickerItem { Name = d.Name, Note = PickerNote(d), Logo = d.Logo, Dimmed = d.Refused != null && !d.FullDisk }).ToList();
            var picker = new ListPicker(items, catalog.IndexOf(selected), "Utiliser un fichier ISO…");
            picker.Picked += i =>
            {
                selected = catalog[i];
                isoPath = null;
                ShowChoose();
            };
            picker.FooterClicked += ChooseIso;
            var anchor = sentence.PickerScreenBounds(0);
            picker.Show(new Point(anchor.Left - S(13), anchor.Bottom + S(8)));
        }

        void ChooseIso()
        {
            using (var dialog = new OpenFileDialog { Filter = "Fichiers ISO (*.iso)|*.iso", Title = "Choisir le fichier pixel-os.iso" })
            {
                if (dialog.ShowDialog(this) != DialogResult.OK) return;
                isoPath = dialog.FileName;
                selected = null;
                ShowChoose();
            }
        }

        /// <summary>Anything worth checking comes first. Checked now, not at startup: the charger may have come out since.</summary>
        Task CheckThenConfirmAsync() => CheckThenAsync(target.Id, ShowConfirm);

        async Task CheckThenAsync(string place, Action next)
        {
            int held = HoldScreen();
            string[] warnings;
            try
            {
                await StopBackgroundMeasureAsync();
                warnings = await engine.GetWarningsAsync(place);
            }
            catch (Exception ex) { warnings = new[] { $"**La vérification de ce PC n'a pas pu se terminer.** {Describe(ex)}" }; }
            if (!ReleaseScreen(held)) return;
            if (warnings.Length == 0) { next(); return; }

            steps.Set(warnings, null);
            Arrange(new[] { new[] { Run.Gray("Avant de"), Run.Black("commencer") } },
                "On peut y aller, mais vérifiez d'abord ceci.", Secondary, steps, 32);
            Footer("Retour", ShowChoose, "Continuer", next);
            primary.Focus();
        }

        // --- Replacing Windows ------------------------------------------------------------
        // Nothing changes on the PC until the last of these, and hop never erases anything: it
        // makes the usual installer, and the Linux installer erases the disk if told to there.

        bool FullDiskOffered => selected != null && selected.FullDisk && isoPath == null;

        /// <summary>Checks first and says plainly why not. Only reads the PC.</summary>
        async Task ReplaceWindowsAsync()
        {
            var system = Current;
            BeginReading(new[] { new[] { Run.Gray("Vérification"), Run.Black("de ce PC") } }, "Seeing what replacing Windows would mean here.");
            FullDiskPlan plan;
            try
            {
                await StopBackgroundMeasureAsync();
                plan = await engine.GetFullDiskPlanAsync(system.Id, target.Id);
            }
            catch (Exception ex) { EndWork(); ShowCantReplaceWindows(Describe(ex)); return; }
            EndWork();

            if (plan.Blocker != null) { ShowCantReplaceWindows(plan.Blocker); return; }
            if (plan.Target.Blocker != null) { ShowCantReplaceWindows(plan.Target.Blocker); return; }
            int short_ = -MaxLinuxGBOn(plan.Target);
            if (short_ > 0) { ShowCantReplaceWindows($"Windows can't release enough space from {plan.Target.InSentence} for the installer. It needs {short_} GB more. Delete some files, or install next to Windows if you can make room."); return; }
            await CheckThenAsync(plan.Target.Id, () => ShowReplaceWarning(plan));
        }

        void ShowCantReplaceWindows(string reason)
        {
            Arrange(new[] { new[] { Run.Gray("Can't replace"), Run.Black("Windows") } }, reason, Secondary, null, 0);
            Footer("Retour", ShowChoose, null, null);
        }

        string DiskOf(FullDiskPlan plan) => $"{plan.DiskName} ({plan.DiskGB} GB)";

        string StopsNote(FullDiskPlan plan) => plan.StopsStarting != null && plan.StopsStarting.Length > 0
            ? $" {string.Join(", ", plan.StopsStarting)} will stop starting too." : "";

        void ShowReplaceWarning(FullDiskPlan plan)
        {
            var system = Current;
            steps.Set(plan.Points, null);
            Arrange(new[]
            {
                new[] { Run.Gray("Replace"), Run.Black("Windows"), Run.Gray("avec"), new Run { Text = system.Name, Color = Ink, Logo = LogoFor(selected) } },
            }, $"Windows and every file on {DiskOf(plan)} will be erased. They can't be recovered.{StopsNote(plan)}", Danger, steps, 24);
            Footer("Retour", ShowChoose, "Continuer", () => ShowReplaceConfirm(plan));
        }

        /// <summary>Typing the word is the one thing that can't happen by accident, so nothing else starts this.</summary>
        void ShowReplaceConfirm(FullDiskPlan plan)
        {
            const string word = "ERASE";
            var system = Current;
            Arrange(new[] { new[] { Run.Gray("Type"), Run.Black(word), Run.Gray("to confirm") } },
                $"hop will set up {system.Name} to erase Windows and every file on {DiskOf(plan)}. They can't be recovered.{StopsNote(plan)}", Danger, eraseWord, 28);
            eraseWord.Font = Theme.Font(15);
            eraseWord.Text = "";
            onEraseWord = () => primary.Enabled = eraseWord.Text == word;
            Footer("Retour", () => ShowReplaceWarning(plan), "Prepare the installer", () =>
            {
                if (eraseWord.Text != word) return;
                fullDisk = true;
                target = plan.Target;
                _ = InstallAsync();
            }, "Annuler", ShowChoose);
            primary.Enabled = false;
            eraseWord.Focus();
        }

        /// <summary>Install asks once more, in place, before touching the disk.</summary>
        void ShowConfirm()
        {
            var system = Current;
            ConfigureDrive(DriveMode.Static, system);
            Arrange(new[]
            {
                new[] { Run.Gray("Installer"), new Run { Text = system.Name, Color = Ink, Logo = LogoFor(selected) } },
                WhereLine(false, Background),
            }, ConfirmNote(), Ink, drive, 64);
            Footer("Retour", ShowChoose, "Démarrer", () => _ = InstallAsync());
            primary.Focus();
        }

        string ConfirmNote()
        {
            int installer = ExpectedInstallerGB;
            int shrink = Math.Max(0, linuxGB + installer - target.TailFreeGB);
            string title = target.InSentence;
            string keeps = target.IsFreeSpace ? "aucun disque n'est réduit" : target.IsWindows ? "Windows garde sa taille" : $"{title} garde sa taille";
            // Free space can't shrink anything, and the engine stops if it's too small. A download could still need more than this.
            string unless = isoPath == null && !target.IsFreeSpace ? "" : "";
            string room = shrink == 0
                ? $"Pixel Duo utilisera environ {linuxGB + installer} Go d'espace libre, donc {keeps}{unless}. Il y copiera l'installateur"
                : target.TailFreeGB > 0
                    ? $"Pixel Duo utilisera {target.TailFreeGB} Go d'espace libre, réduira {title} d'environ {shrink} Go, y copiera l'installateur"
                    : $"Pixel Duo réduira {title} d'environ {shrink} Go, y copiera l'installateur";
            return room + " et l'ajoutera au menu de démarrage. Sauvegardez vos fichiers d'abord et gardez le chargeur branché.";
        }
    }
}
