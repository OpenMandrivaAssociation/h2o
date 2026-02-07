%define commit a9ba592b904684b8d12e9a825e4a579c31999c2b
%define major 0.16
%define libname %mklibname h2o
%define devname %mklibname -d h2o

Name:		h2o
Version:	2026.01.19
Release:	1
Source0:	https://github.com/h2o/h2o/archive/%{commit}.tar.gz
Summary:	H2O - an optimized HTTP/1, HTTP/2 and HTTP/3 server
URL:		https://h2o.examp1e.net/
License:	MIT
Group:		Servers
Requires:	%{libname} = %{EVRD}
BuildRequires:	cmake
BuildRequires:	pkgconfig(zlib)
BuildRequires:	pkgconfig(openssl)
BuildRequires:	pkgconfig(libuv)
BuildRequires:	pkgconfig(libbrotlidec)
BuildRequires:	pkgconfig(ruby)
BuildRequires:	pkgconfig(libcap)
BuildRequires:	bison
BuildSystem:	cmake
BuildOption:	-DWITH_MRUBY:BOOL=ON
BuildOption:	-DWITH_QUIC:BOOL=ON

%description
H2O is an HTTP/1, HTTP/2 and HTTP/3 server optimized for speed.

Written in C and licensed under the MIT license, it can also be
used as a library.

%package -n %{libname}
Summary:	Libraries from the H2O HTTP server
Group:		System/Libraries

%description -n %{libname}
Libraries from the H2O HTTP server

%package -n %{devname}
Summary:	Development files for the H2O HTTP server libraries
Group:		Development/C
Requires:	%{libname} = %{EVRD}

%description -n %{devname}
Development files for the H2O HTTP server libraries

%install -a
mkdir -p %{buildroot}%{_unitdir}
cat >%{buildroot}%{_unitdir}/h2o.service <<'EOF'
[Unit]
Description=H2O - Optimized HTTP/1.x, HTTP/2 and HTTP/3 server
After=network.target

[Service]
Type=simple
ExecStart=%{_bindir}/h2o -c %{_sysconfdir}/h2o/h2o.conf
ExecReload=/bin/kill -HUP $MAINPID
KillMode=process
Restart=always
PrivateTmp=true
ProtectSystem=full

[Install]
WantedBy=multi-user.target
EOF

mkdir -p %{buildroot}%{_sysconfdir}/h2o
cat >%{buildroot}%{_sysconfdir}/h2o/h2o.conf <<'EOF'
# H2O Configuration - OpenMandriva Default
user: h2o
access-log: /var/log/h2o/access.log
error-log: /var/log/h2o/error.log
pid-file: /run/h2o.pid

hosts:
  "localhost":
    listen:
      port: 443
      ssl:
        certificate-file: /etc/pki/tls/certs/localhost.crt
        key-file: /etc/pki/tls/private/localhost.key
        # Enable HTTP/3 (QUIC)
        # Note: Requires UDP port 443 open in firewalld
    paths:
      "/":
        file.dir: /srv/www/html
	file.custom-handler:
	  extension: .php
	  fastcgi.connect:
	    port: /run/php-fpm/www.sock
	    type: unix
EOF

mkdir -p %{buildroot}%{_sysusersdir}
cat >%{buildroot}%{_sysusersdir}/%{name}.conf <<'EOF'
u h2o - "H2O Web Server" /var/lib/h2o -
EOF

mkdir -p %{buildroot}%{_tmpfilesdir}
cat >%{buildroot}%{_tmpfilesdir}/%{name}.conf <<'EOF'
d /run/h2o 0750 h2o h2o -
d %{_localstatedir}/lib/h2o 0750 h2o h2o -
EOF

mkdir -p %{buildroot}%{_localstatedir}/log/h2o

if grep -q '\.\.' %{buildroot}%{_libdir}/pkgconfig/libh2o.pc; then
	# The Version: entry in the pkgconfig files is generated incorrectly,
	# resulting in "Version: .." -- invalid syntax
	LIBVER=$(ls -1 %{buildroot}%{_libdir}/libh2o.so.*.*.* |sed -e 's,.*\.so\.,,')
	sed -i -e "s,\.\.,${LIBVER},g" %{buildroot}%{_libdir}/pkgconfig/*.pc
else
	echo "pkgconfig file generation is fixed, remove the workaround"
	exit 1
fi

%files
%dir %{_sysconfdir}/h2o
%dir %attr(0750,h2o,h2o) %{_localstatedir}/log/h2o
%config(noreplace) %{_sysconfdir}/h2o/h2o.conf
%{_bindir}/h2o
%{_bindir}/h2o-httpclient
%{_bindir}/h2olog
%{_datadir}/h2o
%{_mandir}/man5/h2o.conf.5*
%{_mandir}/man8/h2o.8*
%ghost /run/h2o
%ghost %dir %{_localstatedir}/lib/h2o
%{_unitdir}/h2o.service
%{_sysusersdir}/h2o.conf
%{_tmpfilesdir}/h2o.conf
%doc %{_docdir}/h2o

%files -n %{libname}
%{_libdir}/libh2o.so.%{major}*
%{_libdir}/libh2o-evloop.so.%{major}*

%files -n %{devname}
%{_includedir}/h2o.h
%{_includedir}/h2o
%{_includedir}/picotls.h
%{_includedir}/picotls
%{_includedir}/quicly.h
%{_includedir}/quicly
%{_libdir}/libh2o.so
%{_libdir}/libh2o-evloop.so
%{_libdir}/pkgconfig/libh2o-evloop.pc
%{_libdir}/pkgconfig/libh2o.pc
