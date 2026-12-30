package MechanicsRequirements {
	doc /* What the mechanics of the sorting bin and the firmware that moves it must do. The ids are used in the diagrams, the table and later in the tests. */

	private import RequirementDerivation::*;

	enum def Origin {
		doc /* given: from the owner or from the GitHub issues. added: follows from the given ones or from good practice. proposed: added, with a number that the owner must confirm. */
		enum given;
		enum added;
		enum proposed;
	}
	enum def Method { enum test; enum demonstration; enum inspection; enum calculation; }

	requirement <'R-0'> 'sorting mechanics' { doc /* The mechanics shall take one object at a time and move it into one of four compartments. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::demonstration; }

	package Mechanism {
		requirement <'M-1'> 'right compartment' { doc /* The mechanism shall drop the object into the compartment it is told: metal, plastic, paper or household waste. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::test; }
		requirement <'M-2'> 'reach every compartment' { doc /* The mechanism shall reach all four compartments with servo motors that turn 180 degrees: the plate turns by 90 degrees and tilts to both sides. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'M-3'> 'movement time' { doc /* The object shall be in its compartment at most 2.0 s after the movement starts. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::test; }
		requirement <'M-4'> 'torque reserve' { doc /* At every moment of a movement, each motor shall have at least 1.5 times the torque that a full bottle or a full can needs, at the speed that it has then. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::calculation; }
		requirement <'M-5'> 'reliable movement' { doc /* The object shall fall into the named compartment in at least 98 % of 100 cycles. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::test; }
		requirement <'M-6'> 'survives a jam' { doc /* No part shall break or bend for good when the plate is blocked while the motors push. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'M-7'> 'small objects' { doc /* Objects of 30 mm or more, such as a bottle cap, shall not stay on the plate or get caught in the mechanism. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::test; }
	}

	package Capacity {
		requirement <'C-1'> '20 litres in four compartments' { doc /* The bucket shall hold 20 L, divided into four compartments of 5 L each. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::test; }
		requirement <'C-2'> 'usable volume' { doc /* Each compartment shall hold at least 5 L below the mechanism, measured with the bag in place. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'C-3'> 'separators stay in place' { doc /* The separators shall not move or bend out of place when one compartment is full and the next one is empty. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'C-4'> 'separator material' { doc /* The separators shall be plastic in the final product. The proof of concept may use 4 mm cardboard. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::inspection; }
		requirement <'C-5'> 'stability' { doc /* The bucket with the mechanism shall not fall over when it is tilted by 10 degrees, empty or full. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::test; }
	}

	package Bags {
		requirement <'B-1'> 'own bag per compartment' { doc /* Each compartment shall be able to use its own waste bag. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::demonstration; }
		requirement <'B-2'> 'bag stays in place' { doc /* A bag shall stay fixed and open along its whole edge with a load of 5 kg (5 L of liquid). */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::test; }
		requirement <'B-3'> 'quick bag change' { doc /* One bag shall be changed without tools in at most 30 s, while the other bags stay in place. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::demonstration; }
		requirement <'B-4'> 'bags from the shop' { doc /* The compartments shall take common bags from the shop, not bags made to order. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::inspection; }
	}

	package Objects {
		requirement <'O-1'> 'largest object' { doc /* The largest object of the prototype shall be a 0.5 L water bottle. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::test; }
		requirement <'O-2'> 'reference bottle' { doc /* The design shall use a cylinder of 70 mm diameter and 230 mm length as the largest object (a bottle that is not crushed). */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::inspection; }
		requirement <'O-3'> 'free path' { doc /* The reference bottle shall reach each compartment 50 times in a row without a jam and shall fit completely below the mechanism. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::test; }
		requirement <'O-4'> 'any waste' { doc /* The mechanism shall take any waste that people throw away, up to the size of the largest object, also full bottles. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::test; }
		requirement <'O-5'> 'object mass' { doc /* The mechanism shall move a full 0.5 L bottle, up to 0.55 kg. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::test; }
		requirement <'O-6'> 'any condition' { doc /* Wet, dirty, soft, flat and crushed objects shall reach the named compartment like clean and whole ones. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'O-7'> 'final product' { doc /* The final product shall take objects of up to 25 x 25 x 25 cm. This does not apply to the prototype. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::test; }
	}

	package Production {
		requirement <'P-1'> 'proof of concept' { doc /* The proof of concept shall be the design in mechanics/models: a bucket with two crossed separators and a plate above them that turns and tilts to both sides. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::demonstration; }
		requirement <'P-2'> 'parts we can make' { doc /* Our own parts shall be 3D printed on a Bambu Lab X2D, within 235 x 256 x 256 mm, or cut from sheet. All other parts shall be standard parts. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::inspection; }
		requirement <'P-3'> 'separate modules' { doc /* The mechanism and the separators shall come out of the bucket separately, with standard screws. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::demonstration; }
		requirement <'P-4'> 'easy to clean' { doc /* The plate and the separators shall be cleaned with a damp cloth, without removing the motors. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::demonstration; }
		requirement <'P-5'> 'budget' { doc /* All bought parts and materials for one proof of concept of the whole bin shall cost at most 50 EUR together. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::inspection; }
		requirement <'P-6'> 'servo motors' { doc /* The proof of concept shall use two MG995 servo motors (180 degrees, 10 kg cm). */ attribute origin : Origin = Origin::given; attribute method : Method = Method::inspection; }
	}

	package Safety {
		requirement <'H-1'> 'no harm to people' { doc /* The mechanics shall not hurt anyone in normal use, when a bag is changed or when the plate is jammed. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'H-2'> 'limited force' { doc /* Moving parts that a hand can reach shall not press with more than 50 N. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::test; }
		requirement <'H-3'> 'no sharp edges' { doc /* Edges that people or bags touch shall be rounded. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::inspection; }
		requirement <'H-4'> 'spilled liquid' { doc /* 0.5 L of water poured onto the plate (an open full bottle) shall not reach the motors. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::test; }
	}

	package Selector {
		requirement <'S-1'> 'container selector' { doc /* The firmware shall drive the two servo motors so that the object falls into the chosen compartment. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::demonstration; }
		requirement <'S-2'> 'one position per compartment' { doc /* Each compartment shall have one fixed pair of angles: one for turning and one for tilting. The two turning angles shall be 90 degrees apart. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::inspection; }
		requirement <'S-3'> 'level before turning' { doc /* The plate shall go back to level after each object and shall never turn while it is tilted. */ attribute origin : Origin = Origin::given; attribute method : Method = Method::test; }
		requirement <'S-4'> 'smooth movement' { doc /* Each movement shall speed up evenly and brake evenly, within the times of the calculation: 0.60 s to turn and 0.55 s to tilt. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'S-5'> 'chosen by command' { doc /* The selector shall take the number of the compartment as a command from outside. The proof of concept may go through all four in a loop. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'S-6'> 'calibration' { doc /* The level and the angles of the compartments shall be found with a helper program and set in one place, also after a servo horn was taken off. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::demonstration; }
		requirement <'S-7'> 'range of the servo' { doc /* All angles sent to a servo motor shall stay between 0 and 180 degrees. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::inspection; }
		requirement <'S-8'> 'no contact' { doc /* The plate shall not touch the fork, the disc, the guide ring or the hub at any angle that the firmware uses. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'S-9'> 'safe start' { doc /* After power on, the plate shall go to level before it turns. */ attribute origin : Origin = Origin::added; attribute method : Method = Method::test; }
		requirement <'S-10'> 'time to fall' { doc /* The plate shall stay tilted for at least 1.5 s, so that the object slides off and falls. */ attribute origin : Origin = Origin::proposed; attribute method : Method = Method::test; }
	}

	#derivation connection { end #original ::> 'sorting mechanics'; end #derive ::> Mechanism::'right compartment'; }
	#derivation connection { end #original ::> 'sorting mechanics'; end #derive ::> Capacity::'20 litres in four compartments'; }
	#derivation connection { end #original ::> 'sorting mechanics'; end #derive ::> Bags::'own bag per compartment'; }
	#derivation connection { end #original ::> 'sorting mechanics'; end #derive ::> Objects::'largest object'; }
	#derivation connection { end #original ::> 'sorting mechanics'; end #derive ::> Production::'proof of concept'; }
	#derivation connection { end #original ::> 'sorting mechanics'; end #derive ::> Safety::'no harm to people'; }
	#derivation connection { end #original ::> Mechanism::'right compartment'; end #derive ::> Mechanism::'reach every compartment'; }
	#derivation connection { end #original ::> Mechanism::'right compartment'; end #derive ::> Mechanism::'movement time'; }
	#derivation connection { end #original ::> Mechanism::'right compartment'; end #derive ::> Mechanism::'torque reserve'; }
	#derivation connection { end #original ::> Mechanism::'right compartment'; end #derive ::> Mechanism::'reliable movement'; }
	#derivation connection { end #original ::> Mechanism::'reliable movement'; end #derive ::> Mechanism::'survives a jam'; }
	#derivation connection { end #original ::> Mechanism::'reliable movement'; end #derive ::> Mechanism::'small objects'; }
	#derivation connection { end #original ::> Objects::'largest object'; end #derive ::> Objects::'reference bottle'; }
	#derivation connection { end #original ::> Objects::'largest object'; end #derive ::> Objects::'free path'; }
	#derivation connection { end #original ::> Objects::'largest object'; end #derive ::> Objects::'any waste'; }
	#derivation connection { end #original ::> Objects::'largest object'; end #derive ::> Objects::'final product'; }
	#derivation connection { end #original ::> Objects::'any waste'; end #derive ::> Objects::'object mass'; }
	#derivation connection { end #original ::> Objects::'any waste'; end #derive ::> Objects::'any condition'; }
	#derivation connection { end #original ::> Capacity::'20 litres in four compartments'; end #derive ::> Capacity::'usable volume'; }
	#derivation connection { end #original ::> Capacity::'20 litres in four compartments'; end #derive ::> Capacity::'separators stay in place'; }
	#derivation connection { end #original ::> Capacity::'20 litres in four compartments'; end #derive ::> Capacity::'separator material'; }
	#derivation connection { end #original ::> Capacity::'20 litres in four compartments'; end #derive ::> Capacity::'stability'; }
	#derivation connection { end #original ::> Bags::'own bag per compartment'; end #derive ::> Bags::'bag stays in place'; }
	#derivation connection { end #original ::> Bags::'own bag per compartment'; end #derive ::> Bags::'quick bag change'; }
	#derivation connection { end #original ::> Bags::'own bag per compartment'; end #derive ::> Bags::'bags from the shop'; }
	#derivation connection { end #original ::> Production::'proof of concept'; end #derive ::> Production::'parts we can make'; }
	#derivation connection { end #original ::> Production::'proof of concept'; end #derive ::> Production::'separate modules'; }
	#derivation connection { end #original ::> Production::'proof of concept'; end #derive ::> Production::'easy to clean'; }
	#derivation connection { end #original ::> Production::'parts we can make'; end #derive ::> Production::'budget'; }
	#derivation connection { end #original ::> Production::'parts we can make'; end #derive ::> Production::'servo motors'; }
	#derivation connection { end #original ::> Safety::'no harm to people'; end #derive ::> Safety::'limited force'; }
	#derivation connection { end #original ::> Safety::'no harm to people'; end #derive ::> Safety::'no sharp edges'; }
	#derivation connection { end #original ::> Safety::'no harm to people'; end #derive ::> Safety::'spilled liquid'; }
	#derivation connection { end #original ::> 'sorting mechanics'; end #derive ::> Selector::'container selector'; }
	#derivation connection { end #original ::> Selector::'container selector'; end #derive ::> Selector::'one position per compartment'; }
	#derivation connection { end #original ::> Selector::'container selector'; end #derive ::> Selector::'level before turning'; }
	#derivation connection { end #original ::> Selector::'container selector'; end #derive ::> Selector::'smooth movement'; }
	#derivation connection { end #original ::> Selector::'container selector'; end #derive ::> Selector::'chosen by command'; }
	#derivation connection { end #original ::> Selector::'one position per compartment'; end #derive ::> Selector::'calibration'; }
	#derivation connection { end #original ::> Selector::'one position per compartment'; end #derive ::> Selector::'range of the servo'; }
	#derivation connection { end #original ::> Selector::'one position per compartment'; end #derive ::> Selector::'no contact'; }
	#derivation connection { end #original ::> Selector::'level before turning'; end #derive ::> Selector::'safe start'; }
	#derivation connection { end #original ::> Selector::'level before turning'; end #derive ::> Selector::'time to fall'; }
}
