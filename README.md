*This project has been created as part of the 42 Curriculum by rodrpere.*

# Fly-In
Drones, Drones?, DRONES

Function GameEngine takens a list of Maps as input,
for each map in that list of maps, we will build a graph
out of every single one of these maps

How do I build a graph out of these maps

Map Structure:
    drones: int
    start: Node
    zones: list[Node]
    end: Node
    connections: list[Path]


every graph has a start and a end, each of these being represented
as xy coordenates. Start normally starts as (0,0) and end is (N,M)

since we represent everything in a terminal xy starts
in the top left corner, but theorically considering that the minimal
x coordenates is always a 0 without knowing if Y is positive or negative
we can say that xy of start being (0,0) are the middle point representing
the entrance of this graph:


+y  ^
    │ o      o
    │   o       o
    │ o     o
0,0 o─────────────o> x
    │   o
    │     o   o
    │   o o
-y  v


As one can see, a graph where x is positive and y can be either negative or positive
means we have a cartesian plane with only Q1 and Q4, and each zone can be seen as
each coordenate picked from here, but considering that a full possible cartesian plane
could be formed, we would need to normalize each map to be able to fit into a possible
one quadrant cartesian plane:


y   ^
    │ o  o   o o
    │   o  o  o
    │ o o   o   o
0,0 o─────────────o> x


to do so we are going to need to calculate the mins of all Xs and Ys

Xmin = x for x in Lx
Ymin = y for y in Ly

from Xmin and Ymin we take their absolute value,
and store those as offset of X and Y (Ox, Oy)

Ox = |Xmin|
Oy = |Ymin|

and add to all the coordenates the values of Ox and Oy:

start = (0 + Ox, 0 + Oy) -> (Ox, Oy)
end = (N + Ox, M + Oy) -> (NOX, MOY)

the only downside to this is that we lose the start point as 0,0
the good side is that the offsets are always the starting point
if and only if start is always (0,0) ofcourse.


--- parser example ---

fn validate_options(options: Array<String>) -> None;

fn parse_to_zone(line: Array<String>) -> Zone {
    if not line:
        return ValueError();
    name, sx, sy, *options = line;
    if options:
        validate_options(options);
    
}

fn parse_to_connection(line: Array<String>) -> Connection {
    if not line:
        return ValueError();
    connection, *options = line;
    if options:
        validate_options(options);

}

fn parse_to_drones(line: Array<String>) -> Array<Drone> {
    if not line:
        return ValueError();
    value, *rest = line;
    if rest:
        return ValueError();
    try {
        nbr = int(value);
        if nbr <= 0:
            return ValueError();
    } catch {
        print("Expected Positive Int, got: ${value}");
    }
    return [Drone(i) for i in range(nbr)];
}
