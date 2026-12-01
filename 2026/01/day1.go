package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strconv"
)

func prod(nums []int) int {
	result := 1
	for _, n := range nums {
		result *= n
	}
	return result
}

func main() {
	file, err := os.Open(os.Args[1])
	if err != nil {
		panic(err)
	}
	defer file.Close()

	counts := make(map[int]int)
	nums := []int{}

	scanner := bufio.NewScanner(file)
	for scanner.Scan() {
		n, err := strconv.Atoi(scanner.Text())
		if err != nil {
			panic(err)
		}
		if counts[n] == 0 {
			nums = append(nums, n)
		}
		counts[n]++
	}
	if err := scanner.Err(); err != nil {
		panic(err)
	}

	sort.SliceStable(nums, func(i, j int) bool {
		return counts[nums[i]] > counts[nums[j]]
	})

	fmt.Println("Part 1:", prod(nums[:3]))
	fmt.Println("Part 2:", prod(nums[len(nums)-3:]))
}
