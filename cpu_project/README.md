# CPU Scheduling Project – EBLM341

This project implements six CPU scheduling algorithms given in the Operating Systems course (EBLM341).  
The program reads process information from CSV files and produces scheduling results for each method.

## Implemented Algorithms
The following CPU scheduling algorithms are included:

1. FCFS (First Come First Served)  
2. Preemptive SJF (Shortest Remaining Time First - SRTF)  
3. Non-Preemptive SJF  
4. Round Robin  
5. Preemptive Priority Scheduling  
6. Non-Preemptive Priority Scheduling  

---

## Project Structure

cpu_project/
│
├── src/                # main.py and algorithm source code
├── data/               # case1.csv and case2.csv input files
├── results/            # output files generated for each algorithm
├── docs/               # user manual and project report PDFs
│
└── README.md           # this file

---

## Input Format

The program accepts CSV files with the following columns:

ProcessID, ArrivalTime, BurstTime, Priority

Example:

P1,0,5,2  
P2,1,3,1  
P3,2,4,3  

Two sample inputs are included:

- data/case1.csv  
- data/case2.csv

---

##  How to Run the Program

Run the project using Python:

python3 src/main.py --input data/case1.csv

Or:

python3 src/main.py --input data/case2.csv

The program will automatically generate result files for all scheduling algorithms and save them into:

/results/

Each result includes:

- Gantt chart (timeline)
- Average / Max waiting time  
- Average / Max turnaround time  
- Throughput for T = 50, 100, 150, 200  
- CPU efficiency  
- Context switches  

---

## Documents

Inside /docs:

- user_manual.pdf  
- report.pdf  

---

## Assignment Requirement

This repository includes everything required:

- Source code  
- CSV files  
- Output results  
- User manual  
- Project report  
- README.md