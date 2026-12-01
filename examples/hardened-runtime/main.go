// Minimal HTTP service for demonstrating a hardened runtime (see README.md).
//
// Built with cgo, so the binary links the image's glibc dynamically: it only starts if the runtime
// image provides a compatible C library. GET /info reports what the process can actually do inside
// its container (user, capabilities, no_new_privs, writable root, CA bundle, libc), so the runtime
// hardening can be checked from outside without a shell in the image. `app -check` runs the same
// probe once as a health check (exit 0 = healthy) for runtimes that exec a probe command.
package main

/*
#include <gnu/libc-version.h>
*/
import "C"

import (
	"bufio"
	"crypto/x509"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	"strings"
	"time"
)

type info struct {
	UID            int    `json:"uid"`
	GID            int    `json:"gid"`
	CapEff         string `json:"cap_eff"`
	CapBnd         string `json:"cap_bnd"`
	NoNewPrivs     string `json:"no_new_privs"`
	RootWritable   bool   `json:"root_writable"`
	TmpWritable    bool   `json:"tmp_writable"`
	SystemCerts    int    `json:"system_certs"`
	CertsError     string `json:"certs_error,omitempty"`
	Libc           string `json:"libc"`
	ShellAvailable bool   `json:"shell_available"`
}

func procStatus() map[string]string {
	out := map[string]string{}
	f, err := os.Open("/proc/self/status")
	if err != nil {
		return out
	}
	defer f.Close()
	s := bufio.NewScanner(f)
	for s.Scan() {
		if k, v, ok := strings.Cut(s.Text(), ":"); ok {
			out[k] = strings.TrimSpace(v)
		}
	}
	return out
}

func writable(dir string) bool {
	f, err := os.CreateTemp(dir, ".probe-")
	if err != nil {
		return false
	}
	name := f.Name()
	f.Close()
	os.Remove(name)
	return true
}

func exists(path string) bool {
	_, err := os.Stat(path)
	return err == nil
}

func probe() info {
	st := procStatus()
	i := info{
		UID:            os.Getuid(),
		GID:            os.Getgid(),
		CapEff:         st["CapEff"],
		CapBnd:         st["CapBnd"],
		NoNewPrivs:     st["NoNewPrivs"],
		RootWritable:   writable("/"),
		TmpWritable:    writable(os.TempDir()),
		Libc:           C.GoString(C.gnu_get_libc_version()),
		ShellAvailable: exists("/bin/sh") || exists("/usr/bin/sh") || exists("/bin/bash"),
	}
	if pool, err := x509.SystemCertPool(); err != nil {
		i.CertsError = err.Error()
	} else {
		i.SystemCerts = len(pool.Subjects()) //nolint:staticcheck // only used to count the loaded roots
	}
	return i
}

func main() {
	check := flag.Bool("check", false, "run the probe once and exit 0 if the runtime is healthy")
	addr := flag.String("addr", ":8080", "listen address")
	flag.Parse()

	if *check {
		if i := probe(); i.SystemCerts == 0 || i.Libc == "" {
			fmt.Fprintf(os.Stderr, "unhealthy: %+v\n", i)
			os.Exit(1)
		}
		fmt.Println("ok")
		return
	}

	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		fmt.Fprintln(w, "ok")
	})
	mux.HandleFunc("GET /info", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(probe())
	})
	srv := &http.Server{Addr: *addr, Handler: mux, ReadHeaderTimeout: 5 * time.Second}
	log.Printf("listening on %s (uid %d, glibc %s)", *addr, os.Getuid(), C.GoString(C.gnu_get_libc_version()))
	log.Fatal(srv.ListenAndServe())
}
