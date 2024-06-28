%global apiver 10
%global qvplibdir /usr/qvp/lib64
%global qvpincludedir /usr/qvp/include
%global qvpdatadir /usr/qvp/share
%global qvpbindir /usr/qvp/bin
%global qvplibexecdir /usr/qvp/libexec
%global qvpmandir /usr/qvp/share/man
%global qvpunitdir /usr/qvp/lib/systemd/system


Name:           weston-qvp
Version:        %apiver
Release:        r0
Summary:        Reference compositor for Wayland

License:        MIT
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  glib2-devel
BuildRequires:  libjpeg-turbo-devel
BuildRequires:  pam-devel
# ninja-build is a dependency from meson
BuildRequires:  meson
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(cairo) >= 1.10.0
BuildRequires:  pkgconfig(cairo-xcb)
BuildRequires:  pkgconfig(dbus-1) >= 1.6
BuildRequires:  pkgconfig(lcms2)
BuildRequires:  pkgconfig(libdrm) >= 2.4.30
BuildRequires:  pkgconfig(libevdev)
BuildRequires:  pkgconfig(libinput) >= 0.8.0
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libsystemd) >= 209
BuildRequires:  pkgconfig(libudev) >= 136
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(libxml-2.0) >= 2.6
BuildRequires:  pkgconfig(mtdev) >= 1.1.0
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(pixman-1) >= 0.25.2
BuildRequires:  pkgconfig(wayland-client) >= 1.12.0
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-protocols) >= 1.24
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xcursor)
BuildRequires:  poppler-devel
BuildRequires:  poppler-glib-devel
BuildRequires:  gstreamer1-devel
BuildRequires:  libgbm
BuildRequires:  systemd systemd-rpm-macros
BuildRequires: mesa-qvp

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
Requires:       libcutils systemd libevdev mtdev libgudev libwacom-data libwacom libinput libwayland-cursor libwayland-egl
Requires:       pkgconfig(libdrm) = 2.4.110

%description
Weston is the reference wayland compositor that can run on KMS, under X11
or under another compositor.

%global debug_package %{nil}

%package        libs
Summary:        Weston compositor libraries

%description    libs
This package contains Weston compositor libraries.

%package        demo
Summary:        Weston demo program files

%description    demo
This package contains Weston demo program files.

%package        devel
Summary:        Common headers for weston-qvp
License:        MIT
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description    devel
Common headers for weston-qvp

%prep
#%setup -q
%autosetup -n weston-qvp-10.0.2

%build
# ninja injects -Wl,--no-undefined, which intereferes with LTO, so undo
# the setting.  Thanks to the SuSE folks for the workaround.
export LDFLAGS="%{?build_ldflags} -Wl,-z,undefs"
export CPPFLAGS="-I/usr/include/gbm"
 %meson -Dremoting=false -Dbackend-drm-screencast-vaapi=false  -Dcolor-management-colord=false -Dbackend-x11=false -Dbackend-rdp=false -Dpipewire=false -Dbackend-rdp=false -Dxwayland=true -Dsystemd=true -Dlauncher-logind=true -Ddeprecated-wl-shell=true
 %meson_build


%install
 %meson_install

mkdir -p %{buildroot}%{_unitdir}
mkdir -p %{buildroot}%{_sysconfdir}/systemd/system

install -DpZm 0644 weston-qvp.service %{buildroot}%{_unitdir}/weston-qvp.service
install -DpZm 0644 weston-qvp.path %{buildroot}%{_sysconfdir}/systemd/system/weston-qvp.path

%post
systemctl disable weston-qvp.path
systemctl disable weston-qvp.service

%preun
%systemd_preun weston-qvp.path
%systemd_preun weston-qvp.service

%postun
%systemd_postun_with_restart weston-qvp.path
%systemd_postun_with_restart weston-qvp.service


%check
# may be standalone tests can be done
#%%meson_test

%files
%license COPYING
%doc README.md
%{qvpbindir}/weston
%{qvpbindir}/weston-debug
%{qvpbindir}/weston-info
%{qvpbindir}/weston-screenshooter
%{qvpbindir}/weston-terminal
%{qvpbindir}/wcap-decode
%dir %{qvplibdir}/weston
%{qvplibdir}/weston/cms-static.so
%{qvplibdir}/weston/desktop-shell.so
%{qvplibdir}/weston/fullscreen-shell.so
%{qvplibdir}/weston/hmi-controller.so
%{qvplibdir}/weston/ivi-shell.so
%{qvplibdir}/weston/screen-share.so
%{qvplibdir}/weston/systemd-notify.so
%{qvplibdir}/weston/kiosk-shell.so
%{qvplibdir}/weston/libexec_weston.so*
%{qvplibexecdir}/weston-*
%{qvpmandir}/man1/*.1*
%{qvpmandir}/man5/*.5*
%{qvpmandir}/man7/*.7*
%dir %{qvpdatadir}/weston
%{qvpdatadir}/weston/*.png
%{qvpdatadir}/weston/wayland.svg
%{qvpdatadir}/wayland-sessions/weston.desktop
%{_unitdir}/weston-qvp.service
%{_sysconfdir}/systemd/system/weston-qvp.path

%files libs
%license COPYING
%dir %{qvplibdir}/libweston-%{apiver}
%{qvplibdir}/libweston-%{apiver}/color-lcms.so
#%{qvplibdir}/libbacklight.so
##Disabled for qvp
#%{qvplibdir}/liblibinput-backend.so
#%{qvplibdir}/libsession-helper.so
%{qvplibdir}/libweston-10/xwayland.so

%{qvplibdir}/libweston-10/drm-backend.so
#Added for qvp
%{qvplibdir}/libweston-10/wayland-backend.so
%{qvplibdir}/libweston-%{apiver}/gl-renderer.so
%{qvplibdir}/libweston-%{apiver}/headless-backend.so
%{qvplibdir}/libweston-%{apiver}.so.0*
%{qvplibdir}/libweston-desktop-%{apiver}.so.0*

%files demo
%license COPYING
%{qvpbindir}/weston-calibrator
%{qvpbindir}/weston-clickdot
%{qvpbindir}/weston-cliptest
%{qvpbindir}/weston-confine
%{qvpbindir}/weston-dnd
%{qvpbindir}/weston-editor
%{qvpbindir}/weston-eventdemo
%{qvpbindir}/weston-flower
%{qvpbindir}/weston-fullscreen
%{qvpbindir}/weston-image
%{qvpbindir}/weston-multi-resource
%{qvpbindir}/weston-presentation-shm
%{qvpbindir}/weston-resizor
%{qvpbindir}/weston-scaler
%{qvpbindir}/weston-simple-damage
%{qvpbindir}/weston-content_protection
%{qvpbindir}/weston-simple-dmabuf-egl
%{qvpbindir}/weston-simple-dmabuf-feedback
%{qvpbindir}/weston-simple-dmabuf-v4l
%{qvpbindir}/weston-simple-egl
%{qvpbindir}/weston-simple-shm
%{qvpbindir}/weston-simple-touch
%{qvpbindir}/weston-smoke
%{qvpbindir}/weston-stacking
%{qvpbindir}/weston-subsurfaces
%{qvpbindir}/weston-touch-calibrator
%{qvpbindir}/weston-transformed
%{qvpbindir}/weston-simple-dmabuf-egl-glue

%files devel
%{qvpincludedir}/libweston-%{apiver}/
%{qvpincludedir}/weston/
#%{qvpincludedir}/weston-shared/
%{qvplibdir}/pkgconfig/libweston-%{apiver}.pc
%{qvplibdir}/pkgconfig/libweston-desktop-%{apiver}.pc
%{_libdir}/pkgconfig/weston.pc
%{qvplibdir}/libweston-%{apiver}.so
%{qvplibdir}/libweston-desktop-%{apiver}.so
%{qvpdatadir}/pkgconfig/libweston-%{apiver}-protocols.pc
%{qvpdatadir}/libweston-%{apiver}/protocols/
