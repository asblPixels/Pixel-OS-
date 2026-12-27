# --- Catalog ------------------------------------------------------------
# Strategy 'prepared': hop creates the boot + root partitions, for
#   installers whose easy mode can't use free space (elementary, Pop!_OS).
# Strategy 'freespace': hop leaves unallocated space and the
#   installer's "alongside Windows" option uses it (Ubuntu, Mint).

function New-Entry([string]$Id, [string]$Name, [string]$Note, [string]$Source, [string]$Color, [string]$Logo, [hashtable]$More) {
    $entry = [ordered]@{
        Id = $Id; Name = $Name; Version = $null; Note = $Note; Source = $Source; Color = $Color; Logo = $Logo
        Strategy = 'freespace'; SecureBootOff = $false; Kind = $null; Base = $null; Prefix = $null; Edition = $null
        Mode = $null; Alongside = $null; Manual = $null; ManualExtra = $null; Steps = $null
        Live = $null; LiveFiles = $null; NoBitLocker = $false; MinGB = 0; Notes = $null; BootConfigs = $null; BootEdits = $null; GrubDir = $null; GrubPrefix = $null; GrubFile = 'BOOTX64.EFI'; BootFiles = $null; OwnEsp = $false; EspShell = $null; EspLinuxMB = 0; FullDisk = $null; SecondDisk = $null; Refused = $null
    }
    foreach ($key in $More.Keys) { $entry[$key] = $More[$key] }
    [pscustomobject]$entry
}

# Casper, as it finds itself on a partition, adds an ext4 partition called writable after the last one on
# that disk, up to the end of the disk, for the live system's logs. On a USB stick that's spare space. Here it
# can be the space Linux is meant to go in. Nopersistent turns that off, and goes straight after the kernel's
# path, before any --- or --, because what's after those ends up in the installed system too.
# Safe to run again. See docs/ARCHITECTURE.md.
function Get-CasperBoot {
    @{
        BootConfigs = @('boot/grub/grub.cfg')
        BootEdits = [ordered]@{ '(?m)^(\s*linux(?:efi)?\s+/casper\S*)(?=\s|$)(?![^\n]*\snopersistent(?:\s|$))' = '$1 nopersistent' }
    }
}

# Ubiquity, started from the disk it's installing to, says it can't make partitions there, and shows no way to install
# alongside Windows. See docs/TESTING.md. Its steps stay in the catalog for when a route has been seen to the end.
# hop's own partition gets round that: its manual screen can still use an existing one. So those seen to the end, by id, use
# Strategy 'prepared' and these steps. {ROOTMB} is that partition's size in the MB it shows. Its loader goes on the existing
# EFI partition by itself, and hop's 1 GB LINUXBOOT is left alone. A second disk hasn't been seen to the end, so it's refused.
$UbiquityProven = @('mint-cinnamon', 'mint-mate', 'mint-xfce', 'zorin')

function Get-UbiquityRoute([string]$Id, [string]$Name) {
    if ($Id -notin $UbiquityProven) { return @{ Refused = (Get-UbiquityRefusal $Name) } }
    @{
        Strategy = 'prepared'; Mode = 'Something else'
        Steps = @(
            'Pick your language and keyboard, then click **Continue** until **Installation type**.'
            "It says you can't create, delete or resize partitions on this disk. That's expected: hop has already made the partition, from the {GB} GB it set aside."
            'In the list, click the {ROOTMB} MB partition, then **Change...**.'
            'Set **Use as** to **Ext4 journaling file system**, tick **Format the partition**, set **Mount point** to **/** and click **OK**.'
            'Leave **Device for boot loader installation** as it is, and click **Install Now**. It uses the existing EFI partition by itself.'
            'Check that only that partition is listed to be formatted as **ext4**, then click **Continue**.'
            "Don't format any other partition, including the 1 GB **fat32** one next to it, and don't change the **efi** one.")
        Notes = @("Afterwards this PC starts $Name first. Its menu lists **Windows Boot Manager**, and Windows stays in your PC's boot menu too. The installer also replaces the fallback loader **\EFI\Boot\bootx64.efi** on Windows' EFI partition. Windows' own files there aren't touched.")
    }
}

# Calamares's systems, by id, seen installing next to Windows with these steps and starting afterwards. See docs/TESTING.md.
# A user who followed them got GRUB's rescue prompt. The test got the same once HOPINSTALL was removed and Windows renumbered
# the partitions after it, which hop's Undo no longer does. Replacing Windows is separate, and is offered where it was seen working.
$CalamaresProven = @('debian', 'cachyos')

function Get-CalamaresRefusal([string]$Name) {
    "hop can't install $Name next to Windows yet, because it hasn't seen it start afterwards. Pick another system$(if ($Name -eq 'Debian') { ', or replace Windows with it' })."
}

function Get-UbiquityRefusal([string]$Name) {
    "hop can't install $Name next to Windows or on a second disk yet. Its installer won't make a partition on the disk it starts from, and hop hasn't got it to finish another way."
}

# Official Ubuntu flavours of 26.04 LTS, all published with SHA256SUMS on ubuntu.com.
function New-UbuntuFlavor([string]$Id, [string]$Name, [string]$Note, [string]$Color, [hashtable]$More = @{}) {
    $base = if ($Id -eq 'ubuntu') { 'https://releases.ubuntu.com/26.04/' } else { "https://cdimage.ubuntu.com/$Id/releases/26.04/release/" }
    $settings = @{ Kind = 'ubuntu'; Version = '26.04 LTS'; Base = $base; Prefix = $Id; Alongside = "Install $Name alongside Windows"; Manual = 'Manual installation' }
    $settings += Get-CasperBoot
    foreach ($key in $More.Keys) { $settings[$key] = $More[$key] }
    New-Entry $Id $Name $Note ([uri]$base).Host $Color $Id $settings
}

function New-MintEdition([string]$Edition, [string]$Name, [string]$Note) {
    New-Entry "mint-$Edition" $Name $Note 'the Linux Mint mirror at kernel.org' '#69B53F' 'mint' ((Get-CasperBoot) + (Get-UbiquityRoute "mint-$Edition" $Name) + @{
        Kind = 'mint'; Edition = $Edition; Alongside = 'Install Linux Mint alongside Windows Boot Manager'; Manual = 'Something else' })
}

# How live systems that don't search every partition, as casper does, find the installer.
# Dracut needs the name in root=live:. Its GRUB also runs a media check by default, which is for discs.
# Anaconda protects the whole disk behind /run/initramfs/live, and refuses to install on it. So systemd
# takes that mount point away as it starts, using only kernel arguments, which Secure Boot doesn't check.
# systemd.run on its own would replace the desktop and power off, which the other four arguments prevent.
function Get-DracutBoot([string]$GrubDir) {
    $release = '"systemd.run=/usr/bin/umount -l /run/initramfs/live" systemd.run_success_action=none systemd.run_failure_action=none systemd.unit=graphical.target systemd.wants=kernel-command-line.service'
    @{
        Live = 'LiveOS/squashfs.img'; GrubDir = $GrubDir; BootConfigs = @("$GrubDir/grub.cfg"); EspLinuxMB = 25
        BootEdits = [ordered]@{
            'root=live:CDLABEL=\S+' = "root=live:LABEL=$InstallerLabel $release"
            '\s+rd\.live\.check' = ''
            '(?m)^[ \t]*search\s.*$' = "search --no-floppy --label --set=root $InstallerLabel"
        }
    }
}

# NixOS's live system mounts its files from the ISO's own name, which is written inside its initrd. systemd takes a small
# file that says otherwise, and GRUB can hand the initrd that file as it starts, so nothing is unpacked. It goes in
# system.control because GRUB makes the folders on the way, and NixOS's /etc/systemd/system is a link, which that would replace.
function Get-NixosBoot {
    $menu = 'EFI/BOOT/grub.cfg'
    @{
        Live = 'nix-store.squashfs'; GrubDir = 'EFI/BOOT'; GrubPrefix = '/EFI/BOOT'; BootConfigs = @($menu)
        BootFiles = [ordered]@{ 'EFI/BOOT/hop-iso.conf' = "[Mount]`nWhat=/dev/disk/by-label/$InstallerLabel`nType=vfat`n" }
        BootEdits = [ordered]@{
            '(?m)^([ \t]*initrd[ \t]+\S+/initrd)[ \t]*$' = '$1 newc:etc/systemd/system.control/sysroot-iso.mount.d/hop.conf:/EFI/BOOT/hop-iso.conf'
            '(?m)^([ \t]*)search --set=root --file /EFI/nixos-installer-image[ \t]*$' = "`$1search --no-floppy --label --set=root $InstallerLabel"
        }
    }
}

# Kali's installer is Debian's, not a live system. It looks for its files on discs and USB drives only, and asks udev which
# is which. So a rule, handed to its initrd by GRUB, says hop's partition is one of a USB drive. It then leaves that
# partition alone, and can still use the rest of the disk.
function Get-KaliBoot {
    @{
        Live = 'install.amd/gtk/initrd.gz'; GrubDir = 'boot/grub'; GrubPrefix = '/EFI/kali'; GrubFile = 'grubx64.efi'; BootConfigs = @('boot/grub/grub.cfg')
        BootFiles = [ordered]@{ 'boot/grub/hop.rules' = "ENV{ID_FS_LABEL}==`"$InstallerLabel`", ENV{ID_BUS}=`"usb`", ENV{ID_TYPE}=`"disk`"`n" }
        BootEdits = [ordered]@{ '(?m)^([ \t]*initrd[ \t]+/install\.amd/\S*initrd\.gz)[ \t]*$' = '$1 newc:usr/lib/udev/rules.d/61-hop.rules:/boot/grub/hop.rules' }
    }
}

# Archiso needs the name in archisolabel=, instead of the date stamp it looks for on a disc.
function Get-ArchisoBoot([string[]]$Configs) {
    @{
        Live = 'arch/x86_64/airootfs.sfs'; BootConfigs = $Configs
        BootEdits = [ordered]@{ 'archisosearchuuid=\S+' = "archisolabel=$InstallerLabel" }
    }
}

# Omarchy's live image can be over 4 GB, so it goes on a second partition, as exFAT, which its initramfs can read. From 4.5
# its installer also reads a root image from the same folder, so that whole folder goes there. The boot loader and kernel
# stay on the FAT32 one, and archisolabel= names the second. Its installer hides the disk behind /run/archiso/bootmnt, so
# systemd takes that mount point away as it starts, as for Fedora, then puts the folder back where it was, straight from the
# partition, so 4.5's installer still finds its image. Then that path isn't a mount point, which is all the installer
# checks. It all goes in one edit, because Register-Installer runs them again. Nothing is copied to memory: 4.0.6 installed
# with 8 GB, and 4.5.0-rc3 with 4 GB.
$OmarchyRootImage = 'arch\x86_64\omarchy-root.img.zst'   # what 4.5's installer unpacks, which 4.0 didn't have

# One command each, run in this order as the live system starts, and the rest skipped if one fails. GRUB escapes
# quotes inside quotes, so no shell.
function Get-OmarchyRun([string[]]$Commands) { @($Commands | ForEach-Object { "`"systemd.run=$_`"" }) -join ' ' }

$OmarchyKeepFolder = @(
    'mkdir -p /run/hop'
    'mount --bind /run/archiso/bootmnt/arch /run/hop'
    'umount -l /run/archiso/bootmnt'
    'mkdir -p /run/archiso/bootmnt/arch'
    'mount --bind /run/hop /run/archiso/bootmnt/arch')

# For replacing Windows, nothing may stay open on the disk. The live system copies itself to memory and lets go, which
# 4.5's own menu turns off with copytoram=n, so that goes. Its installer still wants its root image where the disc had
# it, so that's copied to memory too, with its checksum, and the partition is let go again. Together they're about the
# ISO's size, which is what hop asks for in memory, plus room to run.
$OmarchyCopyImage = @(
    'mkdir -p /run/hop /run/archiso/bootmnt/arch'
    'mount -t tmpfs -o size=16g tmpfs /run/archiso/bootmnt/arch'
    'mkdir -p /run/archiso/bootmnt/arch/x86_64'
    "mount -o ro /dev/disk/by-label/$LiveLabel /run/hop"
    'cp /run/hop/arch/x86_64/omarchy-root.img.zst /run/hop/arch/x86_64/omarchy-root.img.zst.sha256 /run/archiso/bootmnt/arch/x86_64/'
    'umount /run/hop')

function Get-OmarchyFullDiskBoot {
    $boot = Get-FullDiskBoot 'archiso'
    $boot.Edits['\s+copytoram=\S+'] = ''
    $boot.Edits[[regex]::Escape((Get-OmarchyRun $OmarchyKeepFolder))] = (Get-OmarchyRun $OmarchyCopyImage)
    $boot
}

function Get-OmarchyBoot {
    $release = (Get-OmarchyRun $OmarchyKeepFolder) + ' systemd.run_success_action=none systemd.run_failure_action=none systemd.unit=multi-user.target systemd.wants=kernel-command-line.service'
    @{
        Live = 'arch/x86_64/airootfs.sfs'; LiveFiles = 'arch\x86_64\*'; GrubDir = 'boot/grub'; BootConfigs = @('boot/grub/grub.cfg')
        BootEdits = [ordered]@{ 'archisosearchuuid=\S+' = "archisolabel=$LiveLabel $release" }
    }
}

# What makes a live system copy itself to memory and let go of the disk it started from, so that
# its installer can erase that disk. Each goes before anything like casper's --- in the kernel's
# line, because what's after that ends up in the installed system too. Word is what must be there
# afterwards. Whether a system gets this at all is up to its catalog entry: see FullDisk below.
# IsoGB and Steps come from the entry.
function Get-FullDiskBoot([string]$Family) {
    switch ($Family) {
        'casper' { @{ Word = 'toram'; Configs = @('boot/grub/grub.cfg'); Edits = [ordered]@{ '(?m)^(\s*linux\s+/casper[^/\s]*/\S+)' = '$1 toram' } } }
        'liveboot' { @{ Word = 'toram'; Configs = @('boot/grub/grub.cfg'); Edits = [ordered]@{ '(?m)^(\s*linux\s+/live/\S+)' = '$1 toram' } } }
        'dracut' { @{ Word = 'rd.live.ram=1'; Configs = @(); Edits = [ordered]@{ 'root=live:LABEL=(\S+)' = 'root=live:LABEL=$1 rd.live.ram=1' } } }
        'archiso' { @{ Word = 'copytoram'; Configs = @(); Edits = [ordered]@{ '(archisobasedir=\S+)' = '$1 copytoram' } } }
    }
}

# Color is the project's brand color, used for its part of the drive in the app.
# Logo names an embedded image (assets/logos/<Logo>.png).
# SecureBootOff: its boot loader or kernel isn't signed, as in Pop!_OS 24.04's ISO, so it can't start with Secure Boot on.
# Live: a file its ISO must have, for systems that aren't Ubuntu-style. Empty means casper, which Read-Iso checks for.
# LiveFiles: what goes on a second, exFAT partition because it's too big for FAT32, as a path pattern on the ISO.
# UntriedFile: in FullDisk or SecondDisk, a file that means this ISO installs in a way hop hasn't tried there, though it
#   has next to Windows. RequiredFile is the opposite: without it, hop hasn't tried it there. See Assert-IsoTriedThere.
# NoBitLocker: its installer refuses a disk with BitLocker on it, even paused. See Assert-NoBitLocker.
# MinGB: the least its installer accepts, or what it needs, if that's more than $MinLinuxGB.
# Notes: anything more to say under its Steps.
# BootConfigs and BootEdits: which copied boot files to change, and how (regex = replacement). The first
#   edit is the one hop can't do without. See Update-BootConfig.
# GrubDir: where its menu is, when GRUB should find the installer partition by label and not /.disk/info.
# GrubPrefix: the folder its GRUB was built to read its menu from, when it looks nowhere else, and GrubFile: which file that GRUB is. See Set-GrubPrefix.
# BootFiles: small text files to add to the installer partition, by path, for BootEdits to point at.
# OwnEsp: with Strategy 'prepared', LINUXBOOT is marked as an EFI partition, for a system that keeps kernels on its own.
# EspShell: the ISO's EFI Shell, for a boot loader that can't leave its own partition. See Get-EspShellScript.
# EspLinuxMB: what its installer adds to the EFI partition, if it doesn't notice running out. Anaconda uses 21 MB, and archinstall's GRUB 16 MB,
#   Debian's about 5 MB and CachyOS's 168 KB, each also replacing \EFI\Boot\bootx64.efi: see docs/TESTING.md.
# Steps: the words to show when the usual choices don't fit its installer. {GB} is the size hop set aside.
# SecondDisk: its Steps and Notes for a disk Windows isn't on, which replace the usual ones. Only for a system really seen
#   installing on a second disk and then starting from it: see docs/TESTING.md. {DISK} names the disk. Without this, a system
#   with its own Steps is refused there. EspLinuxMB here replaces the usual one, for a system that makes its own EFI partition there.
# Refused: why it can't go next to Windows or on a second disk, in plain words. Replacing Windows is separate.
# FullDisk: offers replacing Windows. Only for a system really seen erasing the disk it started from and then
#   starting from that disk: see docs/TESTING.md. IsoGB is its ISO's size, for refusing before the download
#   when memory's short. Steps is what to click, and {DISK} names the disk.
# Kubuntu is missing on purpose: its ISO has a file over 4 GB, which FAT32 cannot hold.
# Pixel OS, live-boot de Debian 13. L'image 0.9.5 et les précédentes écartent le disque de démarrage, donc celui de Windows :
# leur script d'installation est remplacé par celui d'Installe.ps1, qui sait qu'il part de HOPINSTALL. Voir Repair-PixelInstaller.
# Le nom de la partition remplace celui de la clé, pour que le système vivant ne cherche nulle part ailleurs.
function Get-PixelBoot {
    @{
        Live = 'live/filesystem.squashfs'; BootConfigs = @('boot/grub/grub.cfg')
        BootEdits = [ordered]@{
            '(?m)^(\s*linux\s+/live/vmlinuz\s+boot=live)(?!\s+live-media=)' = "`$1 live-media=/dev/disk/by-label/$InstallerLabel"
            '/dev/disk/by-label/PIXEL_OS' = "/dev/disk/by-label/$InstallerLabel"
            '\A(?!set timeout=)' = "set timeout=10`n"
        }
    }
}

function Get-Catalog {
    @(
        New-Entry 'pixel-os' 'Pixel OS' 'Gratuit, conçu à Boussu' 'github.com/asblPixels' '#00A98D' 'pixel-os' ((Get-PixelBoot) + @{
            Kind = 'pixelos'; MinGB = 30
            Steps = @(
                "Le menu de Pix s'ouvre. **Installer Pixel OS** démarre tout seul après 10 secondes."
                "Laissez faire : Pixel OS se copie dans les {GB} Go réservés. **N'éteignez pas l'ordinateur**, cela peut prendre 20 minutes."
                "L'ordinateur redémarre ensuite sur un menu : choisissez **Pixel OS** ou **Windows**, à chaque démarrage."
                'Au premier démarrage, Pix vous guide pour les réglages.')
            Notes = @('Pour seulement regarder, choisissez **Essayer sans installer** dans le menu, avec la flèche du bas. Rien ne change alors sur le disque.') })
    )
}

# Someone's own copy of a system hop knows, for those that don't start the way Ubuntu's do. Named as its project
# names it. If the name is wrong, Read-Iso finds out before the disk changes.
function Get-KnownIso([string]$IsoPath) {
    if ([IO.Path]::GetFileName($IsoPath) -match '^pixel-?os') { return 'pixel-os' }
}

function Get-Distro([string]$Id, [string]$IsoPath) {
    if ($Id -eq 'custom') {
        $known = Get-KnownIso $IsoPath
        if ($known) { return Get-Catalog | Where-Object Id -eq $known }
        return New-Entry 'custom' ([IO.Path]::GetFileNameWithoutExtension($IsoPath)) '' '' '#1D1D1F' '' ((Get-CasperBoot) + @{
            Alongside = 'Install ... alongside Windows'; Manual = 'Manual installation' })
    }
    Get-Catalog | Where-Object Id -eq $Id
}
