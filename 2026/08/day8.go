// Go implementation created by AI by porting the python implementation
// Mostly for comparing which implementation is easiest to read.
// run with: go run day8.go example.txt

package main

import (
	"bufio"
	"fmt"
	"math"
	"os"
	"strconv"
	"strings"
)

func isqrt(x int64) int64 {
	r := int64(math.Sqrt(float64(x)))
	for r*r > x {
		r--
	}
	for (r+1)*(r+1) <= x {
		r++
	}
	return r
}

// Trace the character backwards until its position falls within the seed.
func deriveCharacter(seed string, pos int64) byte {
	size := int64(len(seed))
	for pos >= size {
		k := pos - size
		// Invert the triangular number to find the step n that appended pos.
		n := (isqrt(8*k+1) + 1) / 2
		offset := k - n*(n-1)/2
		// Step n copies positions n-1 through 2*n-2 in reverse order.
		pos = 2*n - 2 - offset
	}
	return seed[pos]
}

func derivePassword(seed string, start, length int64) string {
	start-- // zero-based
	var sb strings.Builder
	for pos := start; pos < start+length; pos++ {
		sb.WriteByte(deriveCharacter(seed, pos))
	}
	return sb.String()
}

func main() {
	f, err := os.Open(os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	defer f.Close()

	params := map[string]string{}
	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 1<<20), 1<<26)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" {
			continue
		}
		if k, v, ok := strings.Cut(line, ": "); ok {
			params[k] = v
		}
	}

	seed := params["Seed"]
	start, _ := strconv.ParseInt(params["Password start"], 10, 64)
	length, _ := strconv.ParseInt(params["Password length"], 10, 64)

	fmt.Println("Part 1:", derivePassword(seed, start, length))
	fmt.Println("Part 2:", derivePassword(seed, start+100000000000000, length))
}
